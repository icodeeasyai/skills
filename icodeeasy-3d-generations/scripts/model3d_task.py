#!/usr/bin/env python3
"""Quote, create, recover, and download iCodeEasy 3D generation and processing tasks."""

from __future__ import annotations

import argparse
import base64
import http.client
import io
import ipaddress
import json
import math
import os
import re
import shutil
import sys
import tempfile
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
    def __init__(self, message, *, status=None, detail=None):
        super().__init__(message)
        self.status = status
        self.detail = detail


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
            result = json.load(response)
        if not isinstance(result, dict):
            raise OperationError("API response must be a JSON object")
        return result
    except urllib.error.HTTPError as exc:
        try:
            detail = json.loads(exc.read())
        except (ValueError, OSError, http.client.HTTPException):
            detail = None
        finally:
            exc.close()
        raise OperationError(f"API request returned HTTP {exc.code}", status=exc.code, detail=redact_secret(detail, key)) from exc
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
    validate_asset_url(url)
    parsed = urllib.parse.urlsplit(url)
    if parsed.fragment or parsed.port is not None:
        raise ValueError("input URLs cannot include an explicit port or fragment")


def validate_image(data):
    png = data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR") and b"IDAT" in data and b"IEND" in data
    jpeg = data.startswith(b"\xff\xd8\xff") and b"\xff\xda" in data and b"\xff\xd9" in data
    if len(data) > 60 * 1024 * 1024 or not (png or jpeg):
        raise ValueError("expected a PNG or JPEG of at most 60 MiB")


def load_request(args):
    if args.request == "-":
        payload = json.load(sys.stdin)
    else:
        with open(args.request, encoding="utf-8") as source:
            payload = json.load(source)
    if isinstance(payload, dict) and "operation" in payload:
        if args.image_file:
            raise ValueError("operations do not support --image-file")
        validate_operation(payload)
        return payload, None
    if not isinstance(payload, dict) or not isinstance(payload.get("model"), str) or not payload["model"].strip():
        raise ValueError("request must be a JSON object containing model")
    if payload.keys() - {"model", "texture", "options", *INPUTS}:
        raise ValueError("unsupported generation request fields")
    # Older request templates can include unset optional fields. The API treats
    # nulls and blank text/URL values as absent, but empty image data is invalid.
    for field, value in list(payload.items()):
        if value is None or (field in ("prompt", "image_url") and isinstance(value, str) and not value.strip()):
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
        validate_image(content)
        payload["image_base64"] = base64.b64encode(content).decode("ascii")
    selected = [name for name in INPUTS if name in payload and not (sketch and name == "prompt")]
    if sketch and selected not in (["image_url"], ["image_base64"]):
        raise ValueError("Sketch requires one image_url, image_base64, or --image-file and an optional prompt")
    if len(selected) != 1:
        raise ValueError("provide exactly one of prompt, image_url, image_base64, or image_views")
    mode = {"prompt": "text", "image_views": "multiview"}.get(selected[0], "image")
    validate_options(model, mode, payload.get("texture", False), options)
    if "options" in payload and not options and model in ("hy-3d-express", "hy-3d-3.1"):
        raise ValueError("omit empty options for this model")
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
        validate_image(base64.b64decode(encoded, validate=True))
    if "image_base64" not in payload and len(json.dumps(payload, ensure_ascii=False).encode()) > 32 * 1024:
        raise ValueError("generation request without image_base64 exceeds 32 KiB")
    return payload, mode


def task_path(task_id):
    if not isinstance(task_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,160}", task_id):
        raise ValueError("invalid task ID")
    return "/v1/3d/tasks/" + task_id


def validate_asset_url(url):
    if not isinstance(url, str) or not url.strip():
        raise OperationError("a valid public HTTPS asset URL is required")
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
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
    if not re.fullmatch(decimal, value) or not 0 < float(value) < math.inf:
        raise ValueError("--max-price-rmb requires a finite positive decimal amount")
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
    task_path(task_id)
    if expected_id is not None and task_id != expected_id:
        raise OperationError("API response returned a different task ID")
    if task.get("status") not in ("queued", "processing", "completed", "failed", "submission_unknown"):
        raise OperationError("unknown task status", detail=task)
    return task_id


def poll(args, root, key, task_id, *, wait):
    deadline = time.monotonic() + args.max_wait if wait else None
    while True:
        task = request_json(root + task_path(task_id), key, args.timeout)
        check_task(task, task_id)
        status = task["status"]
        if status in TERMINAL or not wait:
            return task
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise OperationError("polling timed out; recover this task with poll", detail=task)
        time.sleep(min(args.interval, remaining))


def valid_manifest(data, *, embedded):
    try:
        doc = json.loads(data)
    except (ValueError, RecursionError):
        return False
    if not isinstance(doc, dict) or not isinstance(doc.get("asset"), dict) or doc["asset"].get("version") != "2.0":
        return False
    for name in ("buffers", "images"):
        if not isinstance(doc.get(name, []), list):
            return False
        for item in doc.get(name, []):
            if not isinstance(item, dict):
                return False
            if "uri" in item:
                uri = item["uri"]
                if not isinstance(uri, str) or not uri or (embedded and not (uri.lower().startswith("data:") and "," in uri)):
                    return False
    return True


def valid_glb(source, size):
    header = source.read(12)
    if size < 24 or header[:8] != b"glTF\x02\0\0\0" or int.from_bytes(header[8:], "little") != size:
        return False
    while source.tell() < size:
        first = source.tell() == 12
        chunk = source.read(8)
        length = int.from_bytes(chunk[:4], "little")
        if len(chunk) < 8 or not length or length % 4 or source.tell() + length > size:
            return False
        if first:
            if chunk[4:] != b"JSON" or length > 32 << 20 or not valid_manifest(source.read(length), embedded=True):
                return False
        else:
            source.seek(length, os.SEEK_CUR)
    return True


def has_obj_vertex(data):
    return not data.lstrip().startswith(b"<") and re.search(rb"(?m)^[ \t]*v[ \t]+[+.\d-]", data) is not None


def valid_archive(source, fmt, *, require_obj):
    # Inspect the archive in place. Only sample OBJ prefixes, never extract members.
    try:
        with zipfile.ZipFile(source) as bundle:
            entries = [entry for entry in bundle.infolist() if not entry.is_dir() and entry.file_size]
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
            if position == 27 or not 160 <= size - source.tell() < 176:
                return False
            source.seek(-16, os.SEEK_END)
            return source.read() == bytes.fromhex("f85a8c6adef5d97eece90ce3758f290b")
        end = int.from_bytes(node[:width], "little")
        length = int.from_bytes(node[2 * width:-1], "little")
        if not node[-1] or not source.tell() + node[-1] + length <= end <= size - 160 - node_size:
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
        if fmt == "gltf":
            return size <= 32 << 20 and valid_manifest(source.read(), embedded=False)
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
        if fmt == "obj":
            return has_obj_vertex(header + source.read(1 << 20))
        if fmt == "stl":
            count = int.from_bytes(header[80:84], "little")
            return (count > 0 and size == 84 + 50 * count) or (
                header.startswith(b"solid ") and b"facet normal " in header + source.read(1 << 20))
        if fmt == "gif":
            source.seek(-1, os.SEEK_END)
            return size > 13 and header[:6] in (b"GIF87a", b"GIF89a") and source.read() == b";"
        if fmt == "mp4":
            return valid_mp4(source, size)
    return False


def download(task, output, timeout, *, overwrite):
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
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent, prefix="." + destination.name + ".", suffix=".part", delete=False) as target:
            temporary = Path(target.name)
            # Signed storage links authenticate themselves. API credentials stay on the API host.
            with urllib.request.build_opener(AssetRedirect).open(url, timeout=timeout) as response:
                if getattr(response, "status", 200) != 200 or response.headers.get("Content-Range"):
                    raise OperationError("download did not return a complete response")
                content_type = response.headers.get("Content-Type", "").split(";")[0].strip().lower()
                if content_type in ("text/html", "application/xhtml+xml", "application/xml", "text/xml"):
                    raise AssetFormatError("asset download returned an HTML or XML document")
                content_length = response.headers.get("Content-Length")
                shutil.copyfileobj(response, target)
        if content_length is not None:
            try:
                expected_bytes = int(content_length)
            except ValueError as exc:
                raise OperationError("download returned invalid Content-Length") from exc
            if expected_bytes != temporary.stat().st_size:
                raise OperationError("download was truncated; retry download for the same task")
        if temporary.stat().st_size == 0:
            raise OperationError("download returned an empty file")
        require_obj = task.get("model") in ("hy-3d-format", "tripo-3d-format")
        if not valid_asset(temporary, fmt, require_obj=require_obj):
            raise AssetFormatError(f"downloaded file is not a valid {fmt.upper()} asset")
        if overwrite:
            os.replace(temporary, destination)
        else:
            os.link(temporary, destination)
        return str(destination)
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as exc:
        raise OperationError("download failed; retry download for the same task") from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def parser():
    result = argparse.ArgumentParser(description=__doc__)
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
    return result


def creation_recovery(exc):
    error = exc.detail.get("error") if isinstance(exc.detail, dict) else None
    code = error.get("code") if isinstance(error, dict) else None
    if exc.status == 409:
        if code == "price_changed":
            return "get a new quote and obtain approval before submitting at a higher price"
        if code == "animation_source_unavailable":
            return "check the original animation source task or contact support before paying for any new rig"
        if code == "idempotency_conflict":
            return "use lookup with this key to inspect the original request or contact support"
        return "review the conflict or contact support before submitting again"
    if exc.status == 503 and code in ("generation_unavailable", "operation_unavailable", "rigging_unavailable",
                                     "authentication_unavailable", "asset_storage_unavailable"):
        return "this submission was not accepted. Check availability and price before submitting again"
    if exc.status in (None, 408) or exc.status >= 500:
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
        return "retry download for this task"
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
                raise ValueError("expected a self-contained GLB v2 file with an intact JSON chunk")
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
            if not args.overwrite and Path(args.output).expanduser().exists():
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
            task = request_json(root + endpoint, key, args.timeout, payload=payload,
                                idempotency_key=idempotency_key, max_price_rmb=max_price)
            task_id = check_task(task)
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
            task = request_json(url, api_key(), args.timeout, payload={}, idempotency_key=idempotency_key)
            task_id = check_task(task)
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
            result["output"] = download(task, args.output, args.timeout, overwrite=args.overwrite)
        if task["status"] in ("failed", "submission_unknown"):
            result["recovery_action"] = task_recovery(task, stage)
            emit(result)
            return 1
        emit(result)
        return 0
    except (OperationError, ValueError, OSError) as exc:
        error = {"message": str(exc), "stage": stage}
        if isinstance(exc, OperationError):
            error.update({"http_status": exc.status, "detail": exc.detail})
        result = {"error": error}
        if task_id:
            result["task_id"] = task_id
            if task or (isinstance(exc, OperationError) and not isinstance(exc, AssetFormatError)):
                result["recovery_action"] = task_recovery(task, stage, exc)
        if idempotency_key:
            result["idempotency_key"] = idempotency_key
            if stage == "lookup":
                result["recovery_action"] = "retry lookup with the same key or contact support and do not submit another task"
            elif not task_id and submission_attempted:
                action = creation_recovery(exc if isinstance(exc, OperationError) else OperationError(str(exc)))
                if action:
                    result["recovery_action"] = action
        if task:
            result["task"] = task
        emit(result)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
