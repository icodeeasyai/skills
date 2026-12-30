#!/usr/bin/env python3
"""Quote, create, recover, and download iCodeEasy 3D generation and processing tasks."""

from __future__ import annotations

import argparse
import base64
import errno
import filecmp
import http.client
import io
import ipaddress
import json
import math
import os
import re
import struct
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
import zlib
from pathlib import Path

API_BASES = {
    "https://api.icodeeasy.ai", "https://jp.icodeeasy.ai", "https://us.icodeeasy.ai",
    "https://sg.icodeeasy.ai", "https://hk.icodeeasy.ai",
    "https://api.icodeeasy.cc", "https://jp.icodeeasy.cc", "https://sg.icodeeasy.cc",
}
INPUTS = ("prompt", "image_url", "image_base64", "image_views")
TERMINAL = {"completed", "failed", "submission_unknown"}
RIG_CHECK = "tripo-3d-rigging-check"
RIG = "tripo-3d-rigging"
TRIPO_FORMATS = ("glb", "gltf", "fbx", "obj", "stl")
OUTPUT_FORMATS = set(TRIPO_FORMATS) | {"zip", "3mf", "usdz", "mp4", "gif"}
H_OPTIONS = {"face_limit", "geometry_quality", "enable_image_autofix", "texture_quality", "pbr", "generate_parts"}
MODEL_OPTIONS = {
    "hy-3d-express": set(), "hy-3d-3.1": {"face_count"}, "hy-3d-3.0": {"generate_type", "polygon_type"},
    "tripo-p1": {"face_limit"}, "tripo-p2": {"face_limit", "quad", "delight"},
    "tripo-h3.1": H_OPTIONS | {"quad"}, "tripo-h3.5": H_OPTIONS | {"upscale"},
}
SOURCE_FORMATS = {
    RIG_CHECK: ("glb",), RIG: ("glb",),
    "tripo-3d-animation": (), "hy-3d-motion": (),
    "tripo-3d-format": TRIPO_FORMATS, "tripo-3d-texture": TRIPO_FORMATS,
    "tripo-3d-smartsegment": ("glb",), "hy-3d-component": ("fbx",),
    "hy-3d-format": ("glb", "fbx", "zip"), "hy-3d-retopology": ("glb", "fbx", "obj"),
    "hy-3d-rigging": ("glb", "fbx"), "hy-3d-texture": ("glb", "obj"),
    "hy-3d-uv": ("glb", "fbx", "obj"),
}
ANIMATIONS = {
    "preset:" + name for name in (
        "idle", "walk", "run", "dive", "climb", "jump", "slash", "shoot", "hurt", "fall", "turn",
        "biped:idle", "biped:walk", "biped:run", "biped:jump", "quadruped:walk",
        "hexapod:walk", "octopod:walk", "serpentine:march", "aquatic:march",
    )
}
OPERATION_OPTIONS = {
    "tripo-3d-animation": {"animation": ANIMATIONS, "out_format": ("glb", "fbx")},
    "tripo-3d-format": {"format": ("gltf", "fbx", "usdz", "obj", "stl", "3mf")},
    "hy-3d-format": {"format": ("glb", "fbx", "obj", "stl", "usdz", "mp4", "gif")},
    "hy-3d-motion": {"duration": range(1, 13)},
    "hy-3d-retopology": {"face_level": ("low", "medium", "high"), "polygon_type": ("triangle", "quadrilateral")},
    "hy-3d-rigging": {"motion_type": range(1, 49)},
    "hy-3d-texture": {"pbr": bool, "keep_uv": bool},
}
RIG_OPTIONS = {
    "rig_type": ("biped", "quadruped", "hexapod", "octopod", "avian", "serpentine", "aquatic", "others"),
    "spec": ("tripo", "mixamo", "actorcore", "unity", "unreal", "vrm"),
    "out_format": ("glb", "fbx"),
}


class OperationError(Exception):
    def __init__(self, message, *, status=None, detail=None, retry_after=None):
        super().__init__(message)
        self.status = status
        self.detail = detail
        self.retry_after = retry_after


class AssetFormatError(OperationError):
    """A new signed URL alone cannot fix a mismatched format."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def positive_float(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("must be a finite positive number")
    return number


def emit(value, *, stream=None):
    stream = stream or sys.stdout
    print(json.dumps(value, ensure_ascii=False), file=stream, flush=True)


def base_url(args):
    value = args.base_url.rstrip("/")
    parsed = urllib.parse.urlsplit(value)
    if parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path:
        raise ValueError("base URL must contain only a scheme and host")
    local = parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme != "https" and not (local and parsed.scheme == "http" and args.allow_insecure_localhost):
        raise ValueError("use HTTPS, or explicitly allow HTTP localhost")
    if value not in API_BASES and not args.trust_custom_base_url:
        raise ValueError("custom API hosts require --trust-custom-base-url")
    if not parsed.hostname:
        raise ValueError("base URL requires a host")
    return value


def api_key():
    for name in ("ICODEEASY_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        if os.environ.get(name, "").strip():
            return os.environ[name].strip()
    raise ValueError("set ICODEEASY_API_KEY, OPENAI_API_KEY, or ANTHROPIC_AUTH_TOKEN")


def redact_secret(value, secret):
    if isinstance(value, str):
        return value.replace(secret, "<redacted>")
    if isinstance(value, list):
        return [redact_secret(item, secret) for item in value]
    if isinstance(value, dict):
        return {name: redact_secret(item, secret) for name, item in value.items()}
    return value


def response_fields(pairs):
    # A repeated task ID or status must not silently select the last value.
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON field in API response")
    return fields


def request_json(url, key, timeout, *, payload=None, idempotency_key=None, max_price_rmb=None):
    headers = {"Authorization": "Bearer " + key, "Accept": "application/json"}
    data = None
    if isinstance(payload, bytes):
        data = payload
        headers["Content-Type"] = "model/gltf-binary"
    elif payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if idempotency_key is not None:
        headers["Idempotency-Key"] = idempotency_key
    if max_price_rmb is not None:
        headers["X-Max-Price-RMB"] = max_price_rmb
    request = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=timeout) as response:
            result = json.load(response, object_pairs_hook=response_fields)
        if not isinstance(result, dict):
            raise OperationError("API response must be a JSON object")
        return result
    except urllib.error.HTTPError as exc:
        retry = (exc.headers or {}).get("Retry-After", "").strip()
        retry_after = int(retry) if re.fullmatch(r"[0-9]{1,9}", retry) else None
        try:
            detail = json.loads(exc.read(), object_pairs_hook=response_fields)
        except (ValueError, OSError, http.client.HTTPException):
            detail = None
        finally:
            exc.close()
        raise OperationError(f"API request returned HTTP {exc.code}", status=exc.code,
                             detail=redact_secret(detail, key), retry_after=retry_after) from exc
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as exc:
        raise OperationError("API connection failed or timed out") from exc
    except ValueError as exc:
        raise OperationError("API response contains invalid JSON") from exc


def validate_operation(payload):
    operation = payload["operation"]
    if not isinstance(operation, str) or operation not in SOURCE_FORMATS:
        raise ValueError("unknown 3D operation")
    fields = {"operation", "model_url", "source_task_id", "asset_id"}
    if operation == RIG:
        fields.update(RIG_OPTIONS)
    elif operation != RIG_CHECK:
        fields.add("options")
    if operation in ("tripo-3d-texture", "tripo-3d-smartsegment", "hy-3d-motion"):
        fields.add("prompt")
    if operation in ("tripo-3d-texture", "hy-3d-texture"):
        fields.add("image_url")
    if payload.keys() - fields:
        raise ValueError(f"unsupported request fields for {operation}")
    for field, value in payload.items():
        if field != "options" and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f"{field} must be a non-empty string")
    sources = payload.keys() & {"model_url", "source_task_id", "asset_id"}
    if operation == "hy-3d-motion":
        if sources or not payload.get("prompt") or len(payload["prompt"]) > 128:
            raise ValueError("hy-3d-motion requires only a prompt of 1–128 characters and optional duration")
    elif len(sources) != 1:
        raise ValueError("provide exactly one of model_url, source_task_id, or asset_id")
    if operation == "tripo-3d-animation" and "source_task_id" not in sources:
        raise ValueError("animation requires a completed Tripo rigging source_task_id")
    formats = SOURCE_FORMATS[operation]
    if "asset_id" in sources and "glb" not in formats:
        raise ValueError("this operation cannot use an uploaded GLB")
    for field in sources - {"model_url"}:
        task_path(payload[field])
    for field in ("model_url", "image_url"):
        if field in payload:
            url = payload[field]
            validate_input_url(url)
            if field == "model_url":
                path = urllib.parse.unquote(urllib.parse.urlsplit(url).path)
                if Path(path).suffix.lower().lstrip(".") not in formats:
                    raise ValueError(f"model_url for {operation} must end in one of {formats}")
    if len(payload.get("prompt", "")) > 4096:
        raise ValueError("prompt exceeds 4096 characters")
    if operation.endswith("-texture") and not (payload.get("prompt") or payload.get("image_url")):
        raise ValueError("texture requires an image_url or, for Tripo, a prompt")
    options = payload.get("options", {})
    if not isinstance(options, dict):
        raise OperationError("options must be an object")
    choices = OPERATION_OPTIONS.get(operation, {})
    if operation == RIG:
        options = {k: payload[k] for k in RIG_OPTIONS if k in payload}
        choices = RIG_OPTIONS
    for name in ("format", "animation"):
        if name in choices and name not in options:
            raise ValueError(f"options.{name} is required")
    for name, value in options.items():
        allowed = choices.get(name)
        if allowed is bool:
            valid = type(value) is bool
        elif isinstance(allowed, range):
            valid = type(value) is int and value in allowed
        elif allowed and isinstance(value, str):
            valid = (value if operation == RIG or name == "animation" else value.lower()) in allowed
        else:
            valid = False
        if not valid:
            raise ValueError(f"invalid {name} for {operation}")
    if len(json.dumps(payload, ensure_ascii=False).encode("utf-8")) > 96 * 1024:
        raise ValueError("operation request exceeds 96 KiB")


def validate_options(model, mode, texture, options):
    if model not in MODEL_OPTIONS:
        raise ValueError("unknown 3D model")
    if type(texture) is not bool or (model.startswith("hy-") and texture):
        raise ValueError("invalid texture setting for this model")
    if not isinstance(options, dict) or options.keys() - MODEL_OPTIONS[model]:
        raise ValueError(f"unsupported options for {model}")
    if model == "hy-3d-express" and mode == "multiview":
        raise ValueError("hy-3d-express does not support multiview")
    if model == "hy-3d-3.0":
        kind = options.get("generate_type", "Normal")
        if kind not in ("Normal", "Geometry", "LowPoly", "Sketch"):
            raise ValueError("invalid generate_type")
        if "polygon_type" in options and (kind != "LowPoly" or options["polygon_type"] not in ("triangle", "quadrilateral")):
            raise ValueError("polygon_type requires LowPoly and triangle or quadrilateral")
    if "face_count" in options and (type(options["face_count"]) is not int or options["face_count"] not in (50000, 500000, 1000000, 1500000)):
        raise ValueError("unsupported face_count")
    for name in ("quad", "delight", "pbr", "upscale", "enable_image_autofix", "generate_parts"):
        if name in options and type(options[name]) is not bool:
            raise ValueError(f"{name} must be a boolean")
    if options.get("enable_image_autofix") and mode != "image":
        raise ValueError("enable_image_autofix requires one image")
    if options.get("upscale") and mode == "text":
        raise ValueError("upscale requires image input")
    if options.get("delight") and (mode == "text" or not texture):
        raise ValueError("delight requires image input and texture")
    if options.get("generate_parts") and (texture or options.get("quad")):
        raise ValueError("generate_parts conflicts with texture and quad")
    quality = options.get("geometry_quality", "standard")
    if quality not in ("standard", "detailed") or options.get("texture_quality", "standard") not in ("standard", "detailed", "extreme"):
        raise ValueError("invalid geometry_quality or texture_quality")
    if not texture and (options.get("pbr") or options.get("texture_quality", "standard") != "standard"):
        raise ValueError("pbr and higher texture quality require texture")
    if "face_limit" in options:
        quad = options.get("quad")
        maximum = {
            "tripo-p1": 20000, "tripo-p2": 25000 if quad else 50000,
            "tripo-h3.1": 150000 if quad else (2000000 if quality == "detailed" else 1500000),
            "tripo-h3.5": 5000000 if quality == "detailed" else 2000000,
        }[model]
        if type(options["face_limit"]) is not int or not 500 <= options["face_limit"] <= maximum:
            raise ValueError(f"face_limit must be an integer from 500 to {maximum}")


def validate_input_url(url):
    if not isinstance(url, str) or len(url.encode("utf-8")) > 8192:
        raise ValueError("expected an HTTPS URL of at most 8192 bytes")
    # urlsplit silently removes tabs and line breaks and does not validate escapes.
    if re.search(r"[\x00-\x1f\x7f]|%(?![0-9a-fA-F]{2})", url):
        raise ValueError("input URL has a control character or invalid percent escape")
    validate_asset_url(url)
    parsed = urllib.parse.urlsplit(url)
    if parsed.fragment or parsed.port is not None:
        raise ValueError("input URLs cannot include an explicit port or fragment")


def jpeg_dimensions(data):
    # Skip length-prefixed segments (including EXIF thumbnails) before the frame.
    offset = 2
    while offset + 4 <= len(data) and data[offset] == 0xff:
        marker = data[offset + 1]
        if marker == 0xff:  # marker fill byte
            offset += 1
            continue
        length = int.from_bytes(data[offset + 2:offset + 4], "big")
        end = offset + 2 + length
        if length < 2 or end > len(data) or marker in (0xd9, 0xda):
            break
        if marker in (0xc0, 0xc1, 0xc2):  # baseline, extended sequential, progressive
            if length < 8 or data[offset + 4] != 8 or length != 8 + 3 * data[offset + 9]:
                break
            scan = data.find(b"\xff\xda", end)
            if scan < 0 or data.find(b"\xff\xd9", scan + 2) < 0:
                break
            height = int.from_bytes(data[offset + 5:offset + 7], "big")
            width = int.from_bytes(data[offset + 7:offset + 9], "big")
            return width, height
        offset = end
    raise ValueError("invalid JPEG reference image")


def validate_image_dimensions(model, width, height, size):
    if min(width, height) < 1 or width * height > 40_000_000:
        raise ValueError(f"invalid {width}×{height} reference image, maximum 40 million pixels")
    if model.startswith("hy-"):
        minimum, threshold = 128, 8 << 20
    elif model in ("tripo-h3.1", "tripo-h3.5"):
        minimum, threshold = 256, 10 << 20
    else:
        return
    # The relay checks side lengths after resizing oversized uploads for storage.
    longest = max(width, height)
    if size > threshold and longest > 1536:
        width, height = max(1, width * 1536 // longest), max(1, height * 1536 // longest)
    if min(width, height) < minimum or max(width, height) > 5000:
        raise ValueError(f"{model} reference is {width}×{height} pixels, each side must be {minimum}–5000 pixels")


def validate_image(data, model):
    if len(data) > 60 * 1024 * 1024:
        raise ValueError("Base64 image input must be at most 60 MiB")
    if data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"):
        if (len(data) < 33 or zlib.crc32(data[12:29]) != int.from_bytes(data[29:33], "big")
                or data.find(b"IDAT", 33) < 0 or data.find(b"IEND", 33) < 0):
            raise ValueError("invalid PNG reference image")
        width = int.from_bytes(data[16:20], "big")
        height = int.from_bytes(data[20:24], "big")
    elif data.startswith(b"\xff\xd8\xff"):
        width, height = jpeg_dimensions(data)
    else:
        raise ValueError("expected a PNG or JPEG of at most 60 MiB")
    validate_image_dimensions(model, width, height, len(data))


def request_fields(pairs):
    fields = {}
    for name, value in pairs:
        if name in fields:
            raise ValueError("duplicate JSON field in request")
        if value is None:
            raise ValueError("omit unset fields instead of passing null")
        fields[name] = value
    return fields


def load_request(args):
    if args.request == "-":
        payload = json.load(sys.stdin, object_pairs_hook=request_fields)
    else:
        with open(args.request, encoding="utf-8") as source:
            payload = json.load(source, object_pairs_hook=request_fields)
    if isinstance(payload, dict) and "operation" in payload:
        if args.image_file:
            raise ValueError("operations do not support --image-file")
        validate_operation(payload)
        return payload, None
    if not isinstance(payload, dict) or not isinstance(payload.get("model"), str) or not payload["model"].strip():
        raise ValueError("request must be a JSON object containing model")
    if payload.keys() - {"model", "texture", "options", *INPUTS}:
        raise ValueError("unsupported generation request fields")
    # Older templates can leave optional text or URL inputs blank.
    for field in ("prompt", "image_url"):
        if isinstance(payload.get(field), str) and not payload[field].strip():
            del payload[field]
    model = payload["model"].strip()
    options = payload.get("options", {})
    sketch = model == "hy-3d-3.0" and isinstance(options, dict) and options.get("generate_type") == "Sketch"
    prompt = payload.get("prompt", "")
    if not isinstance(prompt, str) or len(prompt.strip()) > 1024:
        raise ValueError("prompt must be a string of at most 1024 characters")
    if args.image_file:
        if any(field in payload for field in INPUTS if field != "prompt" or not sketch):
            raise ValueError("--image-file requires a request without another input")
        image = Path(args.image_file)
        if image.stat().st_size > 60 * 1024 * 1024:
            raise ValueError("Base64 image input must be at most 60 MiB")
        content = image.read_bytes()
        validate_image(content, model)
        payload["image_base64"] = base64.b64encode(content).decode("ascii")
    selected = [name for name in INPUTS if name in payload and not (sketch and name == "prompt")]
    if sketch and selected not in (["image_url"], ["image_base64"]):
        raise ValueError("Sketch requires one image_url, image_base64, or --image-file and an optional prompt")
    if len(selected) != 1:
        raise ValueError("provide exactly one of prompt, image_url, image_base64, or image_views")
    mode = {"prompt": "text", "image_views": "multiview"}.get(selected[0], "image")
    validate_options(model, mode, payload.get("texture", False), options)
    if not options:
        payload.pop("options", None)
    if mode == "multiview":
        views = payload["image_views"]
        allowed = {"front", "left", "right", "back"}
        if model == "hy-3d-3.1":
            allowed.update(("top", "bottom", "left_front", "right_front"))
        if not isinstance(views, dict) or len(views) < 2 or "front" not in views or views.keys() - allowed:
            raise ValueError("image_views requires front and at least one other supported view")
        for url in views.values():
            validate_input_url(url)
    if "image_url" in payload:
        validate_input_url(payload["image_url"])
    if "image_base64" in payload and not args.image_file:
        data = payload["image_base64"]
        if not isinstance(data, str):
            raise ValueError("image_base64 must be a string")
        encoded = re.sub(r"^data:image/(?:png|jpeg);base64,", "", data.strip())
        if len(encoded) > 80 * 1024 * 1024:
            raise ValueError("Base64 image input must be at most 60 MiB")
        validate_image(base64.b64decode(encoded, validate=True), model)
    if "image_base64" not in payload and len(json.dumps(payload, ensure_ascii=False).encode()) > 64 * 1024:
        raise ValueError("generation request without image_base64 exceeds 64 KiB")
    return payload, mode


def task_path(task_id):
    if not isinstance(task_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,160}", task_id):
        raise ValueError("invalid task ID")
    return "/v1/3d/tasks/" + task_id


def validate_asset_url(url):
    if not isinstance(url, str) or not url.strip():
        raise OperationError("a valid public HTTPS asset URL is required")
    parsed = urllib.parse.urlsplit(url)
    if (parsed.scheme != "https" or not parsed.hostname or re.search(r"[\s\\%@]", parsed.netloc)
            or re.search(r"[\x00-\x1f\x7f]", url)):
        raise OperationError("a valid public HTTPS asset URL is required")
    if parsed.hostname == "localhost" or parsed.hostname.endswith(".localhost"):
        raise OperationError("asset URL must use a public host")
    try:
        address = ipaddress.ip_address(parsed.hostname)
    except ValueError:
        return
    if not address.is_global:
        raise OperationError("asset URL must use a public host")


class AssetRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_asset_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def single_argument(values, name):
    if values is None:
        return None
    if len(values) != 1:
        raise ValueError(f"pass {name} only once")
    return values[0]


def checked_key(values):
    value = single_argument(values, "--idempotency-key")
    if value is None:
        return "idem_" + uuid.uuid4().hex
    if not re.fullmatch(r"[ -~]{1,128}", value) or not value.strip():
        raise ValueError("idempotency key must contain 1–128 printable ASCII characters and cannot be blank")
    return value.strip()


def checked_price(values):
    value = single_argument(values, "--max-price-rmb")
    if value is None:
        return None
    # Send the exact decimal the caller approved, without rounding through a float.
    decimal = r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?"
    if len(value) > 2048 or not re.fullmatch(decimal, value) or not 0 < float(value) < math.inf:
        raise ValueError("--max-price-rmb requires a finite positive decimal amount of at most 2048 characters")
    return value


def output_formats(payload):
    operation = payload.get("operation")
    options = payload.get("options", {})
    if not operation:
        return {"fbx" if options.get("quad") else "glb"}
    if operation == RIG_CHECK:
        return set()
    if operation == RIG:
        return {payload.get("out_format", "glb")}
    if operation == "tripo-3d-animation":
        return {options.get("out_format", "glb").lower()}
    if operation in ("hy-3d-format", "tripo-3d-format"):
        fmt = options["format"].lower()
        return {"obj": {"obj", "zip"}, "gltf": {"gltf", "glb"}}.get(fmt, {fmt})
    if operation in ("tripo-3d-smartsegment", "tripo-3d-texture"):
        return {"glb"}
    if operation == "hy-3d-motion":
        return {"fbx"}
    return OUTPUT_FORMATS - {"gif", "mp4"}


def check_output(output, allowed):
    if not allowed:
        raise ValueError("a rigging check returns riggable and no output file")
    if not allowed <= OUTPUT_FORMATS:
        raise AssetFormatError("unsupported asset format")
    if Path(output).suffix.lower().lstrip(".") not in allowed:
        raise AssetFormatError("choose an output filename ending in " + " or ".join("." + fmt for fmt in sorted(allowed)))


def check_task(task, expected_id=None):
    task_id = task.get("id")
    try:
        task_path(task_id)
    except ValueError as exc:
        raise OperationError("API response lacks a valid task ID") from exc
    if expected_id is not None and task_id != expected_id:
        raise OperationError("API response returned a different task ID")
    if task.get("status") not in ("queued", "processing", "completed", "failed", "submission_unknown"):
        raise OperationError("unknown task status", detail=task)
    if task["status"] not in ("failed", "submission_unknown") and task.get("error") is not None:
        raise OperationError("API response contains a conflicting task status and error", detail=task)
    return task_id


def poll_before_deadline(url, key, timeout, deadline, previous):
    # urllib's socket timeout resets between reads. Bound a slow, chunked
    # response too. Only one read-only GET runs here, never a submit or retry.
    response = None

    def read():
        nonlocal response
        remaining = deadline - time.monotonic()
        if remaining > 0:
            try:
                response = request_json(url, key, min(timeout, remaining))
            except BaseException as exc:
                response = exc

    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    reader.join(min(threading.TIMEOUT_MAX, deadline - time.monotonic()))
    if reader.is_alive() or time.monotonic() >= deadline:
        raise OperationError("polling timed out. Recover this task with poll", detail=previous)
    if isinstance(response, BaseException):
        raise response
    return response


def poll(args, root, key, task_id, *, wait):
    url = root + task_path(task_id)
    deadline = time.monotonic() + args.max_wait if wait else None
    task = None
    while True:
        if wait:
            task = poll_before_deadline(url, key, args.timeout, deadline, task)
        else:
            task = request_json(url, key, args.timeout)
        check_task(task, task_id)
        if task["status"] in TERMINAL or not wait:
            return task
        remaining = deadline - time.monotonic()
        if remaining > 0:
            time.sleep(min(args.interval, remaining))
        if time.monotonic() >= deadline:
            raise OperationError("polling timed out. Recover this task with poll", detail=task)


def valid_manifest(data, *, embedded, references=None):
    return _valid_gltf(data, embedded=embedded, references=references)


def valid_gltf_files(data, files):
    """Recheck external geometry using only the downloader's staged files."""
    return _valid_gltf(data, embedded=False, files=files)


def valid_glb(source, size):
    if size < 24 or source.seek(0, os.SEEK_END) != size:
        return False
    source.seek(0)
    header = source.read(12)
    if header[:8] != b"glTF\x02\0\0\0" or int.from_bytes(header[8:], "little") != size:
        return False
    manifest = binary = None
    while source.tell() < size:
        chunk = source.read(8)
        length = int.from_bytes(chunk[:4], "little")
        if len(chunk) != 8 or not length or length % 4 or source.tell() + length > size:
            return False
        if manifest is None:
            if chunk[4:] != b"JSON" or length > 32 << 20:
                return False
            manifest = source.read(length)
        else:
            if chunk[4:] == b"JSON":
                return False
            if chunk[4:] == b"BIN\0":
                if source.tell() != 28 + len(manifest):
                    return False
                binary = (source, source.tell(), length)
            source.seek(length, os.SEEK_CUR)  # Keep unknown extension chunks.
    return _valid_gltf(manifest, embedded=True, binary=binary)


def _gltf_require(condition):
    if not condition:
        raise ValueError("invalid glTF")


def _gltf_uint(value, minimum=0):
    _gltf_require(type(value) is int and minimum <= value < 1 << 63)
    return value


def _gltf_data(uri):
    header, payload = uri.split(",", 1)
    _gltf_require(not re.search(r"%(?![0-9a-fA-F]{2})", payload))
    raw = urllib.parse.unquote_to_bytes(payload)
    if header.lower().endswith(";base64"):
        raw = base64.b64decode(raw.replace(b"\r", b"").replace(b"\n", b""), validate=True)
    return raw


_GLTF_WIDTH = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
_GLTF_INDEX = {5121: "B", 5123: "H", 5125: "I"}


def _gltf_accessor(a, views):
    def fits(item, count, width, step, span, *, sparse=False):
        view = views[_gltf_uint(item["bufferView"])]
        offset = _gltf_uint(item.get("byteOffset", 0))
        stride = view.get("byteStride", step)
        _gltf_require(offset % width == view.get("byteOffset", 0) % width == 0)
        _gltf_require(not sparse or "byteStride" not in view)
        _gltf_require(stride >= step and offset + (count - 1) * stride + span <= view["byteLength"])

    count = _gltf_uint(a["count"], 1)
    width = _GLTF_WIDTH[_gltf_uint(a["componentType"])]
    _gltf_require(type(a.get("normalized", False)) is bool and not (a.get("normalized") and width == 4))
    rows = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 2, "MAT3": 3, "MAT4": 4}[a["type"]]
    step = span = rows * width
    if a["type"].startswith("MAT"):
        # Matrix columns align to four bytes. The last column needs no trailing padding.
        column = (step + 3) & ~3
        step, span = rows * column, (rows - 1) * column + span
    if "bufferView" in a:
        fits(a, count, width, step, span)
    else:
        _gltf_require("sparse" in a and _gltf_uint(a.get("byteOffset", 0)) == 0)
    if "sparse" in a:
        sparse = a["sparse"]
        n = _gltf_uint(sparse["count"], 1)
        component = _gltf_uint(sparse["indices"]["componentType"])
        _gltf_require(n <= count and component in _GLTF_INDEX)
        w = _GLTF_WIDTH[component]
        fits(sparse["indices"], n, w, w, w, sparse=True)
        fits(sparse["values"], n, width, step, span, sparse=True)


def _gltf_scene(doc):
    accessors = doc["accessors"]
    # Each accessor is scanned once, using the tightest bound for shared indices.
    checks, seen, meshes = {}, set(), set()
    scene = doc["scenes"][_gltf_uint(doc.get("scene", 0))]
    _gltf_require(isinstance(scene["nodes"], list))
    stack = scene["nodes"].copy()
    while stack:
        index = _gltf_uint(stack.pop())
        _gltf_require(index not in seen)
        seen.add(index)
        node = doc["nodes"][index]
        _gltf_require(isinstance(node.get("children", []), list))
        stack.extend(node.get("children", []))
        if "mesh" not in node:
            continue
        mesh = _gltf_uint(node["mesh"])
        if mesh in meshes:
            continue
        meshes.add(mesh)
        primitives = doc["meshes"][mesh]["primitives"]
        _gltf_require(isinstance(primitives, list) and primitives)
        for p in primitives:
            if "material" in p:
                _gltf_require(_gltf_uint(p["material"]) < len(doc.get("materials", [])))
            pos = _gltf_uint(p["attributes"]["POSITION"])
            _gltf_require(accessors[pos]["type"] == "VEC3")
            checks[pos] = None
            count = accessors[pos]["count"]
            for name, attr in p["attributes"].items():
                a = accessors[_gltf_uint(attr)]
                _gltf_require(a["count"] == count)
                if name == "NORMAL":
                    _gltf_require(a["type"] == "VEC3")
                elif name == "TANGENT" or name.startswith(("JOINTS_", "WEIGHTS_")):
                    _gltf_require(a["type"] == "VEC4")
                elif name.startswith("TEXCOORD_"):
                    _gltf_require(a["type"] == "VEC2")
                elif name.startswith("COLOR_"):
                    _gltf_require(a["type"] in ("VEC3", "VEC4"))
            if "indices" in p:
                idx = _gltf_uint(p["indices"])
                a = accessors[idx]
                _gltf_require(a["type"] == "SCALAR" and a["componentType"] in _GLTF_INDEX and not a.get("normalized"))
                checks[idx] = min(checks.get(idx, count), count)
                count = a["count"]
            mode = _gltf_uint(p.get("mode", 4))
            _gltf_require(count >= 3 and (mode in (5, 6) or (mode == 4 and count % 3 == 0)))
    _gltf_require(meshes)
    return checks


def _gltf_values(doc, sources, checks):
    # Overlapping accessors must not cause unbounded rescanning.
    budget = 8 * (500 << 20)

    def scan(item, count, fmt, limit, *, ordered=False):
        nonlocal budget
        view = doc["bufferViews"][item["bufferView"]]
        source, start = sources[view["buffer"]]
        if source is None:  # External BIN pending the second pass after download.
            return
        row = struct.Struct("<" + fmt)
        stride = view.get("byteStride", row.size)
        padding = stride - row.size
        budget -= count * stride - padding
        _gltf_require(budget >= 0)
        record = struct.Struct(row.format + f"{padding}x")
        stream = source.open("rb") if isinstance(source, Path) else source
        try:
            stream.seek(start + view.get("byteOffset", 0) + item.get("byteOffset", 0))
            last = -1
            while count:
                n = min(count, (1 << 20) // stride)
                count -= n
                size = n * stride - (0 if count else padding)
                block = stream.read(size)
                _gltf_require(len(block) == size)
                rows = record.iter_unpack(block if count else block + bytes(padding))
                if limit is None:
                    _gltf_require(all(math.isfinite(x) and math.isfinite(y) and math.isfinite(z) for x, y, z in rows))
                else:
                    for value, in rows:
                        _gltf_require(value < limit and (not ordered or value > last))
                        last = value
        finally:
            if stream is not source:
                stream.close()

    for index, limit in checks.items():
        a = doc["accessors"][index]
        component = a["componentType"]
        if limit is None and component != 5126:
            continue  # Quantized integer positions are always finite.
        fmt = "fff" if limit is None else _GLTF_INDEX[component]
        if "bufferView" in a:
            scan(a, a["count"], fmt, limit)
        if "sparse" in a:
            sparse = a["sparse"]
            indices = sparse["indices"]
            scan(indices, sparse["count"], _GLTF_INDEX[indices["componentType"]], a["count"], ordered=True)
            scan(sparse["values"], sparse["count"], fmt, limit)


def _valid_gltf(data, *, embedded, references=None, binary=None, files=None):
    pending, sources = {}, []

    def resource(uri, size, *, buffer, mime=None):
        _gltf_require(isinstance(uri, str) and uri)
        if uri[:5].lower() == "data:":
            raw = _gltf_data(uri)
            _gltf_require(len(raw) >= size)
            if buffer:
                return io.BytesIO(raw)
            fmt = mime or uri[5:].partition(",")[0].partition(";")[0]
            _gltf_require(valid_texture_stream(io.BytesIO(raw), 0, len(raw), fmt))
            return None
        _gltf_require(not embedded and not re.search(r"[?#]|%(?![0-9a-fA-F]{2})", uri))
        suffix = Path(urllib.parse.unquote(uri, errors="strict")).suffix.lower()
        _gltf_require(suffix == ".bin" if buffer else suffix in (".png", ".jpeg", ".jpg", ".webp"))
        pending[uri] = max(pending.get(uri, 0), size)
        if buffer and files is not None:
            path = Path(files[uri])
            _gltf_require(path.stat().st_size >= size)
            return path
        return None

    try:
        _gltf_require(0 < len(data) <= 32 << 20)
        doc = json.loads(data.decode("utf-8"), parse_constant=lambda _: _gltf_require(False))
        asset = doc["asset"]
        _gltf_require(asset["version"] == "2.0" and asset.get("minVersion", "") in ("", "2.0"))
        for field in ("buffers", "images", "textures", "materials", "bufferViews", "accessors", "meshes", "nodes", "scenes"):
            items = doc.get(field, [])
            _gltf_require(isinstance(items, list) and all(isinstance(i, dict) for i in items))
        for i, buffer in enumerate(doc["buffers"]):
            size = _gltf_uint(buffer["byteLength"], 1)
            if i == 0 and binary is not None:
                _gltf_require("uri" not in buffer and 0 <= binary[2] - size <= 3)
                sources.append(binary[:2])
            else:
                sources.append((resource(buffer["uri"], size, buffer=True), 0))
        views = doc["bufferViews"]
        for view in views:
            buffer = doc["buffers"][_gltf_uint(view["buffer"])]
            end = _gltf_uint(view.get("byteOffset", 0)) + _gltf_uint(view["byteLength"], 1)
            _gltf_require(end <= buffer["byteLength"])
            if "byteStride" in view:
                stride = _gltf_uint(view["byteStride"], 4)
                _gltf_require(stride <= 252 and stride % 4 == 0)
        checked = set()
        for image in doc.get("images", []):
            if "uri" in image:
                _gltf_require("bufferView" not in image)
                resource(image["uri"], 1, buffer=False, mime=image.get("mimeType"))
            else:
                view = views[_gltf_uint(image["bufferView"])]
                mime = image["mimeType"]
                _gltf_require(isinstance(mime, str) and mime)
                source, start = sources[view["buffer"]]
                offset, length = start + view.get("byteOffset", 0), view["byteLength"]
                key = (view["buffer"], offset, length, mime)
                if source is not None and key not in checked:
                    if isinstance(source, Path):
                        with source.open("rb") as stream:
                            _gltf_require(valid_texture_stream(stream, offset, length, mime))
                    else:
                        _gltf_require(valid_texture_stream(source, offset, length, mime))
                    checked.add(key)
        for texture in doc.get("textures", []):
            webp = texture.get("extensions", {}).get("EXT_texture_webp")
            if "source" in texture or webp is None:
                _gltf_require(_gltf_uint(texture["source"]) < len(doc["images"]))
            if webp is not None:
                _gltf_require(_gltf_uint(webp["source"]) < len(doc["images"]))
        for material in doc.get("materials", []):
            pbr = material.get("pbrMetallicRoughness", {})
            for slot in (pbr.get("baseColorTexture"), pbr.get("metallicRoughnessTexture"),
                         material.get("normalTexture"), material.get("occlusionTexture"), material.get("emissiveTexture")):
                if slot is not None:
                    _gltf_require(_gltf_uint(slot["index"]) < len(doc["textures"]))
        for accessor in doc["accessors"]:
            _gltf_accessor(accessor, views)
        _gltf_values(doc, sources, _gltf_scene(doc))
        if references is not None:
            for uri, size in pending.items():
                references[uri] = max(references.get(uri, 0), size)
        return True
    except (ValueError, KeyError, IndexError, TypeError, AttributeError, RecursionError, OSError):
        return False


def has_obj_vertex(data):
    return not data.lstrip().startswith(b"<") and re.search(rb"(?m)^[ \t]*v[ \t]+[+.\d-]", data) is not None


def valid_archive(source, fmt, *, require_obj):
    # Inspect the archive in place. Only sample OBJ prefixes, never extract members.
    try:
        with zipfile.ZipFile(source) as bundle:
            # Finder adds AppleDouble metadata with the same suffix as the
            # model. It may precede the real OBJ and must not count as one.
            entries = [entry for entry in bundle.infolist() if not entry.is_dir() and entry.file_size
                       and not (entry.filename.startswith("__MACOSX/") and
                                entry.filename.rsplit("/", 1)[-1].startswith("._"))]
            names = {entry.filename for entry in entries}
            if fmt == "3mf":
                return {"[Content_Types].xml", "_rels/.rels"} <= names and any(n.lower().endswith(".model") for n in names)
            if fmt == "usdz":
                return any(n.lower().endswith((".usd", ".usda", ".usdc")) for n in names)
            if not require_obj and any(n.lower().endswith((".glb", ".gltf", ".fbx", ".stl", ".3mf", ".usdz",
                                                          ".usd", ".usda", ".usdc")) for n in names):
                return True
            for entry in entries:
                if entry.filename.lower().endswith(".obj"):
                    with bundle.open(entry) as model:
                        return has_obj_vertex(model.read(1 << 20))
    except (zipfile.BadZipFile, RuntimeError, ValueError, EOFError, zlib.error):
        return False
    return False


def valid_binary_fbx(source, size, version):
    if version != 7400 and not 7500 <= version <= 7900:
        return False
    # FBX 7.5 switched to 64-bit node offsets and property lengths.
    width = 4 if version == 7400 else 8
    node_size = 3 * width + 1
    position = 27
    while position + node_size <= size - 160:
        source.seek(position)
        node = source.read(node_size)
        if node == bytes(node_size):
            if position == 27 or not 160 <= size - source.tell() <= 176:
                return False
            source.seek(-16, os.SEEK_END)
            return source.read() == bytes.fromhex("f85a8c6adef5d97eece90ce3758f290b")
        end = int.from_bytes(node[:width], "little")
        properties = int.from_bytes(node[width:2 * width], "little")
        length = int.from_bytes(node[2 * width:-1], "little")
        if not node[-1] or properties > length or not source.tell() + node[-1] + length <= end <= size - 160 - node_size:
            return False
        position = end
    return False


def valid_mp4(source, size):
    # Bound the top-level box walk and skip media data without loading it.
    position, tags = 0, set()
    for _ in range(4096):
        source.seek(position)
        box = source.read(8)
        length = int.from_bytes(box[:4], "big")
        if len(box) != 8 or (not position and (box[4:] != b"ftyp" or length < 16)):
            return False
        if length == 1:
            length = int.from_bytes(source.read(8), "big")
        elif length == 0:
            length = size - position
        position += length
        if not source.tell() <= position <= size:
            return False
        if source.tell() < position:
            tags.add(box[4:])
        if position == size:
            return {b"moov", b"mdat"} <= tags
    return False


def valid_asset(path, fmt, *, require_obj):
    size = path.stat().st_size
    with path.open("rb") as source:
        if fmt == "glb":
            return valid_glb(source, size)
        header = source.read(84)
        if header.lstrip().startswith(b"<"):
            return False
        if fmt in ("zip", "usdz", "3mf"):
            return header.startswith(b"PK\x03\x04") and valid_archive(source, fmt, require_obj=require_obj)
        if fmt == "fbx":
            if header.startswith(b"Kaydara FBX Binary  \0\x1a\0"):
                return valid_binary_fbx(source, size, int.from_bytes(header[23:27], "little"))
            text = header + source.read(1 << 20)
            return text.startswith(b"; FBX ") and b"FBXHeaderExtension:" in text and b"FBXVersion:" in text
        if fmt == "stl":
            count = int.from_bytes(header[80:84], "little")
            if count > 0 and size == 84 + 50 * count:
                return True
            # ASCII solids may be unnamed. Facet tokens may span lines.
            prefix = header + source.read(1 << 20)
            return re.match(rb"\s*solid(?:[ \t][^\r\n]*)?[\r\n]\s*facet\s+normal\s+", prefix, re.I) is not None
        if fmt == "gif":
            source.seek(-1, os.SEEK_END)
            return size > 13 and header[:6] in (b"GIF87a", b"GIF89a") and source.read() == b";"
        if fmt == "mp4":
            return valid_mp4(source, size)
    return False


TEXTURE_TYPES = {"png", "jpeg", "webp"}
MAX_FILES = 64
MAX_DOWNLOAD = 500 << 20


def normalized_format(extension):
    extension = extension.lower().lstrip(".")
    return "jpeg" if extension == "jpg" else extension


def file_format(name):
    return normalized_format(Path(name).suffix)


def sidecar_name(reference, *, uri=False):
    # Loose assets are archived together. Never follow paths or URLs from a model.
    name = reference[2:] if reference.startswith("./") else reference
    if uri:
        name = urllib.parse.unquote(name)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", name):
        raise AssetFormatError("expected a companion file in the same directory")
    return name


def texture_name(args):
    # MTL map options precede a single flat filename. Reject ambiguous paths.
    while args and args[0].startswith("-"):
        flag = args.pop(0).lower()
        if flag in ("-o", "-s", "-t"):
            count = 0
            for value in args[:3]:
                try:
                    float(value)
                except ValueError:
                    break
                count += 1
        elif flag == "-mm":
            count = 2
        elif flag in ("-blendu", "-blendv", "-boost", "-texres", "-clamp", "-bm", "-imfchan", "-type", "-cc", "-colorspace"):
            count = 1
        else:
            count = 0
        if not count or len(args) <= count:
            raise AssetFormatError("invalid texture map options in MTL file")
        args = args[count:]
    if len(args) != 1 or file_format(args[0]) not in TEXTURE_TYPES:
        raise AssetFormatError("missing or unsupported MTL texture")
    return sidecar_name(args[0])


def valid_face_index(ref, counts):
    # Position, position/UV, position//normal, or all three. Negative indices
    # refer to the vertices seen at this point in the OBJ.
    parts = ref.split("/")
    if len(parts) > 3:
        return False
    for index, part in enumerate(parts):
        if index == 1 and not part and len(parts) == 3:
            continue
        if not re.fullmatch(r"[+-]?[0-9]{1,19}", part) or not 0 < abs(int(part)) <= counts[index]:
            return False
    return True


def wavefront_references(path, fmt, needed):
    references = {}
    counts = [0, 0, 0]
    has_material = False
    name_budget = 8 << 20
    with path.open("rb") as source:
        for line in iter(lambda: source.readline((1 << 20) + 1), b""):
            if line.startswith(b"\xef\xbb\xbf"):
                line = line[3:]
            content = line.partition(b"#")[0].strip()
            if len(line) > 1 << 20 or content.endswith(b"\\"):
                raise AssetFormatError("unsupported Wavefront line length or continuation")
            if not content:
                continue
            keyword, *args = content.decode("utf-8", "surrogateescape").split()
            keyword = keyword.lower()
            if fmt == "obj":
                if keyword in ("v", "vt", "vn"):
                    required = 1 if keyword == "vt" else 3
                    try:
                        valid = len(args) >= required and all(math.isfinite(float(x)) for x in args)
                    except ValueError:
                        valid = False
                    if not valid:
                        raise AssetFormatError("invalid OBJ vertex")
                    counts[("v", "vt", "vn").index(keyword)] += 1
                elif keyword == "f":
                    if len(args) < 3 or not all(valid_face_index(arg, counts) for arg in args):
                        raise AssetFormatError("invalid OBJ face indices")
                elif keyword == "mtllib":
                    if not args or any(file_format(name) != "mtl" for name in args):
                        raise AssetFormatError("invalid OBJ material reference")
                    for ref in args:
                        references[sidecar_name(ref)] = 1
                elif keyword == "usemtl":
                    material = " ".join(args)
                    if material not in needed:
                        name_budget -= len(content) + 64
                        if not material or name_budget < 0:
                            raise AssetFormatError("invalid OBJ material name or count")
                        needed.add(material)
            elif keyword == "newmtl":
                if not args:
                    raise AssetFormatError("invalid material in MTL file")
                has_material = True
                needed.discard(" ".join(args))
            elif keyword.startswith("map_") or keyword in ("bump", "disp", "decal", "refl", "norm"):
                if not has_material:
                    raise AssetFormatError("texture map without a material in MTL file")
                references[texture_name(args)] = 1
            if len(references) >= MAX_FILES:
                raise AssetFormatError("too many companion files")
    if fmt == "obj" and not counts[0]:
        raise AssetFormatError("missing OBJ vertices")
    if fmt == "mtl" and not has_material:
        raise AssetFormatError("missing material in MTL file")
    return references


def asset_location(url):
    """Compare sibling names without changing the signed download URL."""
    parsed = urllib.parse.urlsplit(url)
    directory, _, filename = parsed.path.rpartition("/")
    filename = urllib.parse.unquote(filename)
    if "/" in filename:
        # Storage can sign a whole 3D object key as one URL segment. Only
        # recognize the archive layout, including the optional attempt ID.
        if directory or not re.fullmatch(
                r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}/model3d/3d_[A-Za-z0-9_-]{1,157}/"
                r"(?:[0-9a-f]{32}/)?files/[A-Za-z0-9][A-Za-z0-9._-]{0,127}", filename):
            return None, ""
        directory, _, filename = filename.rpartition("/")
    return (parsed.scheme, parsed.netloc.lower(), directory), filename


def sidecar_url(task, name):
    primary, _ = asset_location(task["asset_url"])
    matches = []
    for item in task.get("assets") or []:
        if not isinstance(item, dict) or not isinstance(item.get("url"), str):
            continue
        directory, actual = asset_location(item["url"])
        if directory is not None and directory == primary and actual.lower() == name.lower():
            matches.append((item, actual))
    if len(matches) != 1:
        raise AssetFormatError(f"missing or ambiguous companion file {name} in task assets")
    item, actual = matches[0]
    fmt = item.get("format")
    if actual != name or not isinstance(fmt, str) or normalized_format(fmt) != file_format(name):
        raise AssetFormatError(f"companion file {name} has inconsistent metadata")
    return item["url"]


def valid_texture_stream(stream, offset, size, fmt):
    # Lightweight file checks only. Pixel decoding belongs to the service.
    if size < 20 or not isinstance(fmt, str):
        return False
    fmt = normalized_format(fmt.lower().split("/")[-1])
    stream.seek(offset)
    header = stream.read(min(33, size))
    stream.seek(offset + size - 12)
    tail = stream.read(12)
    if fmt == "png":
        if len(header) != 33 or not header.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR") or tail != b"\0\0\0\0IEND\xaeB\x60\x82":
            return False
        width, height = struct.unpack(">II", header[16:24])
        if not 0 < width * height <= 8192 ** 2:
            return False
        stream.seek(offset + 8)
        image_data = False
        while stream.tell() < offset + size:
            chunk = stream.read(8)
            length, tag = int.from_bytes(chunk[:4], "big"), chunk[4:]
            if len(chunk) != 8 or stream.tell() + length + 4 > offset + size:
                return False
            image_data |= tag == b"IDAT" and length > 0
            crc = zlib.crc32(tag)
            while length:
                block = stream.read(min(1 << 20, length))
                if not block:
                    return False
                length -= len(block)
                crc = zlib.crc32(block, crc)
            if stream.read(4) != crc.to_bytes(4, "big"):
                return False
            if tag == b"IEND":
                return image_data and stream.tell() == offset + size
        return False
    if fmt == "jpeg":
        if not header.startswith(b"\xff\xd8\xff") or not tail.endswith(b"\xff\xd9"):
            return False
        stream.seek(offset)
        last = b""
        while stream.tell() < offset + size:
            block = stream.read(min(1 << 20, offset + size - stream.tell()))
            if not block:
                return False
            if b"\xff\xda" in last + block:
                return True
            last = block[-1:]
        return False
    if fmt != "webp" or header[:4] != b"RIFF" or header[8:12] != b"WEBP" or int.from_bytes(header[4:8], "little") != size - 8:
        return False
    if header[12:16] == b"VP8 ":
        return size > 30 and header[23:26] == b"\x9d\x01\x2a"
    if header[12:16] == b"VP8L":
        return size > 25 and header[20:21] == b"\x2f"
    return header[12:16] == b"VP8X" and size > 38


def valid_texture(path, fmt):
    with path.open("rb") as stream:
        return valid_texture_stream(stream, 0, path.stat().st_size, fmt)


def fetch_file(url, path, timeout, remaining):
    validate_asset_url(url)
    # Signed links authenticate themselves. API credentials stay on the API host.
    with urllib.request.build_opener(AssetRedirect).open(url, timeout=timeout) as response:
        if getattr(response, "status", 200) != 200 or response.headers.get("Content-Range"):
            raise OperationError("download did not return a complete response")
        content_type = response.headers.get("Content-Type", "").split(";")[0].strip().lower()
        if content_type in ("text/html", "application/xhtml+xml", "application/xml", "text/xml"):
            raise AssetFormatError("asset download returned an HTML or XML document")
        length = response.headers.get("Content-Length")
        if length is not None and not re.fullmatch(r"[0-9]{1,20}", length):
            raise OperationError("download returned invalid Content-Length")
        if length is not None and int(length) > remaining:
            raise AssetFormatError("model and companion files exceed 500 MiB")
        with path.open("xb") as target:
            os.chmod(path, 0o600)
            while True:
                block = response.read(1 << 20)
                if not block:
                    break
                if not target.tell() and block[:128].lstrip().lower().startswith((b"<!doctype html", b"<html", b"<?xml")):
                    raise AssetFormatError("asset download returned an HTML or XML document")
                if len(block) > remaining:
                    raise AssetFormatError("model and companion files exceed 500 MiB")
                target.write(block)
                remaining -= len(block)
            if length is not None and int(length) != target.tell():
                raise OperationError("download was truncated; retry download for the same task")
            if not target.tell():
                raise OperationError("download returned an empty file")
    return remaining


def sibling_parts(task, fmt, destination):
    """Only expand a loose component set when asset_url itself is a part."""
    assets = task.get("assets", [])
    if not isinstance(assets, list) or len(assets) > MAX_FILES:
        raise AssetFormatError("invalid task asset list")
    # Before per-file labels, Hunyuan split tasks returned a flat list of
    # GLB parts. Never infer a split for mixed formats or explicitly tagged files.
    if (task.get("model") == "hy-3d-component" and fmt == "glb" and len(assets) > 1
            and all(isinstance(item, dict) and "partial" not in item and "auxiliary" not in item
                    and isinstance(item.get("format"), str) and normalized_format(item["format"]) == "glb"
                    for item in assets)):
        assets = [dict(item, partial=True) for item in assets]
    if not any(isinstance(item, dict) and item.get("partial") for item in assets):
        return []
    main = asset_location(task["asset_url"])
    matches = [item for item in assets if isinstance(item, dict) and isinstance(item.get("url"), str)
               and asset_location(item["url"]) == main]
    if main[0] is None or len(matches) != 1:
        raise AssetFormatError("missing or ambiguous primary model in task assets")
    primary = matches[0]
    if not primary.get("partial"):
        return []
    if primary.get("auxiliary") or not isinstance(primary.get("format"), str) or normalized_format(primary["format"]) != fmt:
        raise AssetFormatError("inconsistent primary component in task assets")
    # A second format may just be another export of a single part. The API
    # groups parts by format, and only non-auxiliary parts form a complete set.
    parts = []
    for item in assets:
        if not isinstance(item, dict) or not item.get("partial") or item.get("auxiliary"):
            continue
        if not isinstance(item.get("format"), str) or not isinstance(item.get("url"), str):
            raise AssetFormatError("incomplete component metadata in task assets")
        if normalized_format(item["format"]) != fmt:
            continue
        name = sidecar_name(asset_location(item["url"])[1])
        url = sidecar_url(task, name)
        if url != item["url"]:
            raise AssetFormatError(f"component {name} must be in the primary model directory")
        if item is primary:
            continue
        if name.casefold() == destination.name.casefold():
            raise OperationError(f"output conflicts with component {name}; choose another output name")
        parts.append((name, url))
    if not parts:
        raise AssetFormatError("incomplete component set in task assets")
    return parts


def stage_model(task, primary, fmt, timeout, remaining, staged):
    remaining = fetch_file(task["asset_url"], primary, timeout, remaining)
    if fmt not in ("gltf", "obj"):
        require_obj = task.get("model") in ("hy-3d-format", "tripo-3d-format")
        if not valid_asset(primary, fmt, require_obj=require_obj):
            raise AssetFormatError(f"downloaded file is not a valid {fmt.upper()} asset")
        return remaining
    needed_materials = set()
    if fmt == "gltf":
        if primary.stat().st_size > 32 << 20:
            raise AssetFormatError("glTF manifest exceeds 32 MiB")
        data, uris, references = primary.read_bytes(), {}, {}
        if not valid_manifest(data, embedded=False, references=uris):
            raise AssetFormatError("downloaded file is not a valid glTF asset")
        for uri, minimum in uris.items():
            name = sidecar_name(uri, uri=True)
            references[name] = max(references.get(name, 0), minimum)
    else:
        references = wavefront_references(primary, fmt, needed_materials)
    main_url = asset_location(task["asset_url"])
    for item in task.get("assets", []):
        if isinstance(item, dict) and item.get("requires_sidecars") and isinstance(item.get("url"), str):
            if not references and asset_location(item["url"]) == main_url:
                raise AssetFormatError("task requires companion files but the model has no supported references")
    seen = set()
    while references:
        name, minimum = references.popitem()
        if name in seen:
            continue
        # Parts can share a library, texture or buffer. Fetch it once but
        # validate each model's material bindings and byte ranges separately.
        new_file = name not in staged
        if new_file:
            if len(staged) >= MAX_FILES - 1:
                raise AssetFormatError("too many companion files")
            path = primary.parent / name
            remaining = fetch_file(sidecar_url(task, name), path, timeout, remaining)
            staged[name] = path
        path = staged[name]
        kind = file_format(name)
        if path.stat().st_size < minimum:
            raise AssetFormatError(f"companion file {name} is shorter than declared")
        if kind == "mtl":
            references.update(wavefront_references(path, "mtl", needed_materials))
        elif new_file and kind != "bin" and not valid_texture(path, kind):
            raise AssetFormatError(f"invalid texture file {name}")
        seen.add(name)
    if needed_materials:
        raise AssetFormatError("missing OBJ material definitions in referenced MTL files")
    if fmt == "gltf" and uris:
        files = {uri: primary.parent / sidecar_name(uri, uri=True) for uri in uris}
        if not valid_gltf_files(data, files):
            raise AssetFormatError("invalid glTF buffer data")
    return remaining


def publish_new(staged, destination):
    try:
        os.link(staged, destination)
    except OSError as exc:
        if exc.errno not in (errno.ENOTSUP, errno.ENOSYS, errno.EPERM, errno.EXDEV):
            raise
        # Reserve a new name exclusively on volumes without hard links.
        with destination.open("xb") as reserved:
            original = os.fstat(reserved.fileno())
        try:
            if not os.path.samestat(destination.lstat(), original):
                raise FileExistsError("destination changed before download completed")
            os.replace(staged, destination)
        except OSError:
            if destination.exists() and os.path.samestat(destination.lstat(), original):
                destination.unlink(missing_ok=True)
            raise


def publish_files(primary, destination, companions, overwrite):
    # Serialize only the final publication. A concurrent task must not reuse
    # a file that another task can still roll back.
    lock = destination.parent / ".model3d-publish.lock"
    if companions:
        try:
            lock.mkdir()
        except FileExistsError as exc:
            raise OperationError("download directory is busy; retry in a separate directory") from exc
    created = {}
    try:
        for staged in companions:
            path = destination.parent / staged.name
            try:
                publish_new(staged, path)
            except FileExistsError:
                if path.is_symlink() or not path.is_file() or not filecmp.cmp(staged, path, shallow=False):
                    raise OperationError(f"companion file {path.name} conflicts with an existing file; choose a new directory")
            else:
                created[path] = path.stat()
        if companions:
            # After linking or reusing files, check their actual spelling. A
            # case-insensitive volume can hide a broken reference after export.
            required = {item.name.casefold(): item.name for item in companions}
            with os.scandir(destination.parent) as entries:
                for entry in entries:
                    expected = required.get(entry.name.casefold())
                    if expected is not None and entry.name != expected:
                        raise OperationError(f"filename case conflict for {expected}; choose a new directory")
        if overwrite:
            os.replace(primary, destination)
        else:
            publish_new(primary, destination)
    except BaseException:
        # Keep the previous model and any pre-existing dependencies intact.
        for path, original in created.items():
            if path.exists() and os.path.samestat(path.lstat(), original):
                path.unlink(missing_ok=True)
        raise
    finally:
        if companions:
            lock.rmdir()


def download(task, output, timeout, *, overwrite, sidecars=None):
    if task.get("status") != "completed":
        raise OperationError("task must be completed before downloading", detail=task)
    if "riggable" in task or task.get("model") == RIG_CHECK:
        raise OperationError("a rigging check returns riggable and no output file")
    url = task.get("asset_url", "")
    validate_asset_url(url)
    destination = Path(output).expanduser().absolute()
    fmt = task.get("asset_format", "")
    if not isinstance(fmt, str):
        raise AssetFormatError("invalid task asset_format")
    fmt = fmt.strip().lower().lstrip(".")
    url_ext = Path(urllib.parse.unquote(urllib.parse.urlsplit(url).path)).suffix.lower().lstrip(".")
    if url_ext in OUTPUT_FORMATS:
        if fmt and fmt != url_ext:
            raise AssetFormatError("task asset_format and asset URL extension disagree")
        fmt = url_ext
    check_output(destination, {fmt} if fmt else OUTPUT_FORMATS)
    fmt = destination.suffix.lower().lstrip(".")
    if destination.exists() and not overwrite:
        raise ValueError("output exists; choose another path or pass --overwrite")
    parts = sibling_parts(task, fmt, destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".model3d-") as directory:
            primary = Path(directory) / "primary"
            staged = {}
            remaining = stage_model(task, primary, fmt, timeout, MAX_DOWNLOAD, staged)
            for name, part_url in parts:
                staged[name] = primary.parent / name
                remaining = stage_model(dict(task, asset_url=part_url), staged[name], fmt, timeout, remaining, staged)
            companions = list(staged.values())
            publish_files(primary, destination, companions, overwrite)
            if sidecars is not None:
                sidecars.extend(str(destination.parent / item.name) for item in companions)
            return str(destination)
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as exc:
        raise OperationError("download failed; retry download for the same task") from exc


def parser():
    result = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    result.add_argument("--base-url", default="https://api.icodeeasy.ai")
    result.add_argument("--trust-custom-base-url", action="store_true")
    result.add_argument("--allow-insecure-localhost", action="store_true")
    result.add_argument("--timeout", type=positive_float, default=60)
    commands = result.add_subparsers(dest="command", required=True)
    commands.add_parser("models", help="discover current models, modes, and prices")
    commands.add_parser("operations", help="list available post-processing operations and prices")
    commands.add_parser("rigging", help="check Tripo rigging availability and price")
    upload = commands.add_parser("upload", help="upload an embedded GLB v2 (up to 10 MiB) for processing")
    upload.add_argument("file")
    upload.add_argument("--dry-run", action="store_true")
    upload.add_argument("--confirm-upload", action="store_true")
    for name in ("quote", "create", "run"):
        command = commands.add_parser(name)
        command.add_argument("--request", required=True, help="generation or operation JSON file, or - for stdin")
        command.add_argument("--image-file", help="local PNG/JPEG single-image reference")
        if name != "quote":
            confirmation = command.add_mutually_exclusive_group()
            confirmation.add_argument("--confirm-paid", action="store_true")
            confirmation.add_argument("--confirm-check", action="store_true", help="submit a free Tripo rigging check")
            command.add_argument("--dry-run", action="store_true")
            command.add_argument("--idempotency-key", action="append")
            command.add_argument("--max-price-rmb", action="append", help="maximum approved price in RMB for a paid task")
    lookup = commands.add_parser("lookup", help="look up an existing submission by key without creating a task")
    lookup.add_argument("--idempotency-key", action="append", required=True)
    lookup.add_argument("--dry-run", action="store_true")
    polling = commands.add_parser("poll")
    polling.add_argument("task_id")
    polling.add_argument("--wait", action="store_true")
    for command in (commands.choices["run"], polling):
        command.add_argument("--interval", type=positive_float, default=5)
        command.add_argument("--max-wait", type=positive_float, default=900)
    downloading = commands.add_parser("download")
    downloading.add_argument("task_id")
    downloading.add_argument("--output", required=True)
    commands.choices["run"].add_argument("--output")
    for command in (commands.choices["run"], downloading):
        command.add_argument("--overwrite", action="store_true")
    for command in commands.choices.values():
        command.allow_abbrev = False
    return result


def api_error_code(exc):
    error = exc.detail.get("error") if isinstance(exc.detail, dict) else None
    return error.get("code") if isinstance(error, dict) else None


def completed_without_link(exc, expected_id):
    # On an idempotent create replay the outer code remains submission_unknown.
    # Promote only an explicit completed receipt for the requested task.
    if exc.status != 503 or api_error_code(exc) not in ("download_unavailable", "submission_unknown"):
        return None
    task = exc.detail
    if task.get("status") != "completed" or (expected_id is not None and task.get("id") != expected_id):
        return None
    try:
        task_path(task.get("id"))
    except ValueError:
        return None
    return task


def creation_recovery(exc):
    code = api_error_code(exc)
    if exc.status == 409:
        if code == "price_changed":
            return ("if an earlier submission is uncertain, use lookup with the same key first. "
                    "Get a new quote and obtain approval before submitting at a higher price")
        if code == "animation_source_unavailable":
            return "check the original animation source task or contact support before paying for any new rig"
        if code == "idempotency_conflict":
            return "use lookup with this key to inspect the original request or contact support"
        return "review the conflict or contact support before submitting again"
    if exc.status == 503 and code in ("generation_unavailable", "operation_unavailable", "rigging_unavailable",
                                     "authentication_unavailable", "asset_storage_unavailable"):
        return "this submission was not accepted. Check availability and price before submitting again"
    if exc.status in (None, 408, 499) or exc.status >= 500:
        return "use lookup with this idempotency key and do not submit another task"
    return None


def task_recovery(task, stage, exc=None):
    status = task.get("status") if task else None
    if status == "failed":
        return "this task failed. Review the task error before deciding whether to submit again"
    if status == "submission_unknown":
        return "contact support with this task ID before submitting again"
    if status == "completed" and stage == "download":
        if "riggable" in task or task.get("model") == RIG_CHECK:
            return "read riggable from the completed check"
        if isinstance(exc, AssetFormatError):
            return "check the task's asset_format and file extension or contact support with this task ID"
        return "retry download for this task in an empty directory without creating another task"
    return "poll this task and do not create another"


def main(argv=None):
    args = parser().parse_args(argv)
    task_id = getattr(args, "task_id", None)
    idempotency_key = None
    submission_attempted = False
    task = None
    stage = args.command
    try:
        root = base_url(args)
        if args.command == "upload":
            with Path(args.file).expanduser().open("rb") as source:
                content = source.read(10 * 1024 * 1024 + 1)
            if len(content) > 10 * 1024 * 1024:
                raise ValueError("GLB upload exceeds 10 MiB")
            if not valid_glb(io.BytesIO(content), len(content)):
                raise ValueError("expected a self-contained GLB v2 file with a valid mesh and complete buffers")
            url = root + "/v1/3d/rigging/assets"
            if args.dry_run:
                emit({"dry_run": True, "method": "POST", "url": url, "bytes": len(content)})
                return 0
            if not args.confirm_upload:
                raise ValueError("uploading a local GLB requires --confirm-upload")
            emit(request_json(url, api_key(), args.timeout, payload=content))
            return 0
        if args.command in {"run", "download"} and args.output is not None:
            if args.command == "download":
                check_output(args.output, OUTPUT_FORMATS)
            output = Path(args.output).expanduser()
            if output.is_dir() or (output.parent.exists() and not output.parent.is_dir()):
                raise ValueError("choose an output file under a valid directory")
            if not args.overwrite and (output.exists() or output.is_symlink()):
                raise ValueError("output exists; choose another path or pass --overwrite")
        if args.command in {"quote", "create", "run"}:
            payload, mode = load_request(args)
            operation = payload.get("operation")
            if args.command == "run" and args.output is not None:
                check_output(args.output, output_formats(payload))
            endpoint = "/v1/3d/generations"
            if operation in (RIG, RIG_CHECK):
                endpoint = "/v1/3d/rigging" + ("/check" if operation == RIG_CHECK else "")
                del payload["operation"]
            elif operation:
                endpoint = "/v1/3d/operations"
            if args.command == "quote":
                if operation:
                    raise ValueError("use rigging or operations to query post-processing prices")
                quote = {"model": payload["model"], "mode": mode, "texture": payload.get("texture", False)}
                if "options" in payload:
                    quote["options"] = payload["options"]
                emit(request_json(root + "/v1/3d/quote", api_key(), args.timeout, payload=quote))
                return 0
            max_price = checked_price(args.max_price_rmb)
            if operation == RIG_CHECK:
                if max_price is not None:
                    raise ValueError("--max-price-rmb applies only to paid submissions")
                if args.confirm_paid or not (args.confirm_check or args.dry_run):
                    raise ValueError("submitting a free rigging check requires --confirm-check")
            elif args.confirm_check or not (args.confirm_paid or args.dry_run):
                raise ValueError("creating a paid task requires --confirm-paid. Use --dry-run to inspect")
            idempotency_key = checked_key(args.idempotency_key)
            if args.dry_run:
                preview = dict(payload)
                if "image_base64" in preview:
                    preview["image_base64"] = "<base64 image>"
                envelope = {"dry_run": True, "method": "POST", "url": root + endpoint,
                            "idempotency_key": idempotency_key, "payload": preview}
                if max_price is not None:
                    envelope["max_price_rmb"] = max_price
                emit(envelope)
                return 0
            key = api_key()
            # Preserve the key before a submission can become uncertain.
            emit({"stage": "create", "idempotency_key": idempotency_key}, stream=sys.stderr)
            stage = "create"
            submission_attempted = True
            receipt = request_json(root + endpoint, key, args.timeout, payload=payload,
                                   idempotency_key=idempotency_key, max_price_rmb=max_price)
            task_id = check_task(receipt)
            task = receipt
            if args.command == "run":
                emit({"id": task_id, "status": task["status"], "idempotency_key": idempotency_key}, stream=sys.stderr)
                stage = "poll"
                if task["status"] not in TERMINAL:
                    task = poll(args, root, key, task_id, wait=True)
        elif args.command == "lookup":
            idempotency_key = checked_key(args.idempotency_key)
            url = root + "/v1/3d/tasks/lookup"
            if args.dry_run:
                emit({"dry_run": True, "method": "POST", "url": url, "idempotency_key": idempotency_key, "payload": {}})
                return 0
            receipt = request_json(url, api_key(), args.timeout, payload={}, idempotency_key=idempotency_key)
            task_id = check_task(receipt)
            task = receipt
        elif args.command in {"models", "operations", "rigging"}:
            emit(request_json(root + "/v1/3d/" + args.command, api_key(), args.timeout))
            return 0
        else:
            task = poll(args, root, api_key(), task_id, wait=args.command == "poll" and args.wait)
        result = dict(task)
        if idempotency_key:
            result["idempotency_key"] = idempotency_key
        if args.command == "download" or (args.command == "run" and args.output and task.get("status") == "completed"):
            stage = "download"
            sidecars = []
            result["output"] = download(task, args.output, args.timeout, overwrite=args.overwrite, sidecars=sidecars)
            result["sidecars"] = sidecars
        if task["status"] in ("failed", "submission_unknown"):
            result["recovery_action"] = task_recovery(task, stage)
            emit(result)
            return 1
        emit(result)
        return 0
    except (OperationError, ValueError, OSError, KeyboardInterrupt) as exc:
        interrupted = isinstance(exc, KeyboardInterrupt)
        error = {"message": "interrupted by user" if interrupted else str(exc), "stage": stage}
        completed = None
        if isinstance(exc, OperationError):
            error.update({"http_status": exc.status, "detail": exc.detail})
            if exc.retry_after is not None:
                error["retry_after"] = exc.retry_after
            completed = completed_without_link(exc, task_id)
        result = {"error": error}
        if task_id:
            result["task_id"] = task_id
            if interrupted or task or (isinstance(exc, OperationError) and not isinstance(exc, AssetFormatError)):
                result["recovery_action"] = task_recovery(task, stage, exc)
        if idempotency_key:
            result["idempotency_key"] = idempotency_key
            if stage == "lookup":
                result["recovery_action"] = "retry lookup with the same key or contact support and do not submit another task"
            elif not task_id and submission_attempted:
                action = creation_recovery(exc if isinstance(exc, OperationError) else OperationError(str(exc)))
                if action:
                    result["recovery_action"] = action
        if completed:
            task = completed
            result["task_id"] = task["id"]
            delay = max(5, exc.retry_after or 0)
            result["recovery_action"] = (f"This task completed. Wait {delay} seconds for fresh download links, "
                                         "then poll this task or use lookup with the original key and do not submit another task")
        if task:
            result["task"] = task
        emit(result)
        return 130 if interrupted else 1


if __name__ == "__main__":
    raise SystemExit(main())
