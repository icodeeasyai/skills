"""Exercise the installed 3D task CLI without paid or external requests."""

from __future__ import annotations

import base64
import http.client
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import zipfile
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import product
from pathlib import Path
from unittest.mock import patch

HUNYUAN_36 = ("hy-3d-3.6", "hy-3d-3.6-flash")
SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "model3d_task.py"
SPEC = importlib.util.spec_from_file_location("model3d_task", SCRIPT)
cli = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cli)
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAQAAAAEAAQAAAAB0CZXLAAAAH0lEQVR4nO3BAQ0AAADCoPdPbQ43"
    "oAAAAAAAAAAAvg0hAAAB8Wch7gAAAABJRU5ErkJggg=="
)  # 256 × 256


TRIANGLE = base64.b64decode("AAAAAAAAAAAAAAAAAACAPwAAAAAAAAAAAAAAAAAAgD8AAAAA")
TRIANGLE_URI = "data:application/octet-stream;base64," + base64.b64encode(TRIANGLE).decode()


def triangle_manifest(uri=None):
    buffer = {"byteLength": len(TRIANGLE)}
    if uri is not None:
        buffer["uri"] = uri
    return {
        "asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3",
                       "min": [0, 0, 0], "max": [1, 1, 0]}],
        "bufferViews": [{"buffer": 0, "byteLength": len(TRIANGLE)}], "buffers": [buffer],
    }


def make_glb(manifest=None):
    binary = b""
    if manifest is None:
        manifest = json.dumps(triangle_manifest()).encode()
        binary = len(TRIANGLE).to_bytes(4, "little") + b"BIN\0" + TRIANGLE
    part = manifest + b" " * (-len(manifest) % 4)
    return (b"glTF\x02\0\0\0" + (20 + len(part) + len(binary)).to_bytes(4, "little")
            + len(part).to_bytes(4, "little") + b"JSON" + part + binary)


def make_fbx(version, *, empty=False):
    header = b"Kaydara FBX Binary  \0\x1a\0" + version.to_bytes(4, "little")
    width = 4 if version == 7400 else 8
    node_size = 3 * width + 1
    node = (len(header) + node_size + 1).to_bytes(width, "little") + bytes(2 * width) + b"\x01A"
    footer = bytes(144) + bytes.fromhex("f85a8c6adef5d97eece90ce3758f290b")
    return header + (b"" if empty else node) + bytes(node_size) + footer


def archive(entries):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as bundle:
        for name, content in entries.items():
            bundle.writestr(name, content)
    return data.getvalue()


@contextmanager
def fake_api():
    recorded = []
    states = ["processing", "completed"]

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            data = self.rfile.read(int(self.headers["Content-Length"]))
            if self.path.endswith("/rigging/assets"):
                recorded.append((self.command, self.path, dict(self.headers), data))
                self.send_json(201, {"id": "asset_123", "expires_at": "2030-01-01T12:00:00Z"})
                return
            payload = json.loads(data)
            recorded.append((self.command, self.path, dict(self.headers), payload))
            if self.path.endswith("/quote"):
                body = {"price_rmb": 1.25}
                status = 200
            elif self.path.endswith("/tasks/lookup"):
                body = {"id": "3d_same_task", "status": "processing"}
                status = 200
            else:
                body = {"id": "3d_same_task", "status": "queued", "progress": 0}
                status = 202
            self.send_json(status, body)

        def do_GET(self):
            recorded.append((self.command, self.path, dict(self.headers), None))
            if self.path.endswith("/models"):
                self.send_json(200, {"data": [{"id": "hy-3d-3.6"}]})
            elif self.path.endswith("/download.glb"):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(make_glb())
            else:
                status = states.pop(0) if states else "completed"
                self.send_json(200, {"id": "3d_same_task", "status": status,
                                     "asset_url": "https://assets.example.test/download.glb", "cost_rmb": 1.25})

        def send_json(self, status, body):
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(body).encode())

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    root = f"http://127.0.0.1:{server.server_port}"
    try:
        yield root, recorded, states
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def invoke(arguments, *, root=None):
    options = [] if root is None else ["--base-url", root, "--trust-custom-base-url", "--allow-insecure-localhost"]
    stdout, stderr = io.StringIO(), io.StringIO()
    with patch.dict(os.environ, {"ICODEEASY_API_KEY": "test-account-key"}, clear=True), redirect_stdout(stdout), redirect_stderr(stderr):
        code = cli.main(options + arguments)
    return code, json.loads(stdout.getvalue()), stderr.getvalue()


class Model3DTaskTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.request = self.root / "request.json"
        self.request.write_text(json.dumps({"model": "hy-3d-3.6", "prompt": "A teapot", "texture": False}), encoding="utf-8")

    def test_installed_script_dry_run_needs_no_auth_or_siblings(self):
        installed = self.root / "isolated" / "scripts" / SCRIPT.name
        installed.parent.mkdir(parents=True)
        shutil.copy2(SCRIPT, installed)
        run = subprocess.run([sys.executable, str(installed), "run", "--request", str(self.request), "--dry-run", "--idempotency-key", "known-key"], env={}, capture_output=True, text=True, check=False)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["payload"]["model"], "hy-3d-3.6")
        self.assertEqual(result["idempotency_key"], "known-key")
        self.assertEqual(result["url"], "https://api.icodeeasy.ai/v1/3d/generations")

    def test_post_processing_previews_all_operations_without_network(self):
        source = {"source_task_id": "3d_completed"}
        asset = {"asset_id": "asset_123"}
        for operation, fields in [
            ("tripo-3d-rigging-check", asset),
            ("tripo-3d-rigging", {**asset, "rig_type": "biped", "spec": "unity", "out_format": "fbx"}),
            ("tripo-3d-animation", {**source, "options": {"animation": "preset:walk"}}),
            ("tripo-3d-format", {**source, "options": {"format": "3MF"}}),
            ("tripo-3d-texture", {**source, "prompt": "blue ceramic"}),
            ("tripo-3d-smartsegment", {**asset, "prompt": "handle"}),
            ("hy-3d-component", {"model_url": "https://example.com/model.FBX?signature=sample"}),
            ("hy-3d-format", {**asset, "options": {"format": "GIF"}}),
            ("hy-3d-motion", {"prompt": "jump", "options": {"duration": 12}}),
            ("hy-3d-rigging", {**source, "options": {"motion_type": 48}}),
            ("tripo-3d-texture", {**asset, "image_url": "https://example.com/ref.png"}),
        ]:
            with self.subTest(operation=operation), patch.object(cli, "request_json", side_effect=AssertionError):
                payload = {"operation": operation, **fields}
                self.request.write_text(json.dumps(payload))
                code, result, _ = invoke(["run", "--request", str(self.request), "--dry-run"])
                self.assertEqual(code, 0, result)
                endpoint = {"tripo-3d-rigging-check": "rigging/check", "tripo-3d-rigging": "rigging"}.get(operation, "operations")
                self.assertEqual(result["url"], f"https://api.icodeeasy.ai/v1/3d/{endpoint}")
                self.assertEqual(result["payload"], fields if endpoint != "operations" else payload)

    def test_invalid_operations_never_submit(self):
        source = {"source_task_id": "3d_completed"}
        for operation, fields in [
            ("other", source),
            ("tripo-3d-rigging-check", {**source, "rig_type": "biped"}),
            ("tripo-3d-rigging", {**source, "out_format": "stl"}),
            ("tripo-3d-rigging", {**source, "asset_id": "another"}),
            ("tripo-3d-animation", {"asset_id": "asset", "options": {"animation": "preset:walk"}}),
            ("tripo-3d-animation", {**source, "options": {"animation": "walk"}}),
            ("tripo-3d-format", source),
            ("tripo-3d-texture", source),
            ("tripo-3d-smartsegment", {"model_url": "https://localhost/a.glb"}),
            ("hy-3d-component", {"asset_id": "asset"}),
            ("hy-3d-component", {"model_url": "https://example.com/wrong.glb"}),
            ("hy-3d-motion", {**source, "prompt": "jump"}),
            ("hy-3d-motion", {"prompt": "jump", "options": {"duration": True}}),
            ("hy-3d-motion", {"prompt": "x" * 129}),
            ("hy-3d-component", {**source, "options": {"motion_type": 1}}),
            ("hy-3d-rigging", {**source, "options": {"motion_type": 49}}),
            ("tripo-3d-texture", {**source, "image_url": "https://example.com/x", "options": {"pbr": 1}}),
            ("hy-3d-rigging", {"source_task_id": "../other"}),
            ("hy-3d-rigging", {**source, "model": "tripo-h3.5"}),
        ]:
            with self.subTest(operation=operation, fields=fields), patch.object(cli, "request_json", side_effect=AssertionError):
                self.request.write_text(json.dumps({"operation": operation, **fields}))
                code, result, _ = invoke(["create", "--request", str(self.request), "--dry-run"])
                self.assertEqual(code, 1, result)

    def test_operation_catalogs_confirmation_and_task_recovery(self):
        with fake_api() as (root, requests, states):
            for cmd in ("operations", "rigging"):
                self.assertEqual(invoke([cmd], root=root)[0], 0)
                self.assertEqual(requests[-1][:2], ("GET", "/v1/3d/" + cmd))
            for operation, endpoint, flag in [
                ("tripo-3d-rigging-check", "rigging/check", "--confirm-check"),
                ("tripo-3d-rigging", "rigging", "--confirm-paid"),
                ("hy-3d-rigging", "operations", "--confirm-paid"),
            ]:
                request = {"operation": operation, "source_task_id": "3d_completed"}
                self.request.write_text(json.dumps(request))
                args = ["run", "--request", str(self.request), "--interval", "0.001", "--idempotency-key", operation]
                requests.clear()
                with patch.object(cli, "request_json", side_effect=AssertionError):
                    self.assertEqual(invoke(args, root=root)[0], 1)
                    wrong = "--confirm-check" if flag == "--confirm-paid" else "--confirm-paid"
                    self.assertEqual(invoke([*args, wrong], root=root)[0], 1)
                    self.assertEqual(invoke(["quote", "--request", str(self.request)], root=root)[0], 1)
                states[:] = ["processing", "completed"]
                code, result, _ = invoke([*args, flag], root=root)
                self.assertEqual(code, 0, result)
                self.assertEqual([r[:2] for r in requests], [
                    ("POST", "/v1/3d/" + endpoint),
                    ("GET", "/v1/3d/tasks/3d_same_task"),
                    ("GET", "/v1/3d/tasks/3d_same_task"),
                ])
                self.assertEqual(requests[0][2]["Idempotency-Key"], operation)
                self.assertEqual(requests[0][3], request if endpoint == "operations" else {"source_task_id": "3d_completed"})

    def test_local_glb_upload_is_explicit_and_binary(self):
        glb = self.root / "model.glb"
        content = make_glb()
        with patch.object(cli, "request_json", side_effect=AssertionError):
            for data in (b"wrong", make_glb(b"{bad"), make_glb(b'{"asset":{"version":"2.0"},"buffers":[{"uri":"data.bin"}]}')):
                glb.write_bytes(data)
                self.assertEqual(invoke(["upload", str(glb), "--dry-run"])[0], 1)
                self.assertEqual(invoke(["upload", str(glb), "--confirm-upload"])[0], 1)
            glb.write_bytes(content)
            self.assertEqual(invoke(["upload", str(glb)])[0], 1)
            code, preview, _ = invoke(["upload", str(glb), "--dry-run"])
            self.assertEqual(code, 0, preview)
            self.assertEqual(preview["bytes"], len(content))
        with fake_api() as (root, requests, _):
            code, result, _ = invoke(["upload", str(glb), "--confirm-upload"], root=root)
        self.assertEqual(code, 0, result)
        self.assertEqual(result["id"], "asset_123")
        self.assertEqual(requests[0][:2], ("POST", "/v1/3d/rigging/assets"))
        self.assertEqual(requests[0][2]["Content-Type"], "model/gltf-binary")
        self.assertEqual(requests[0][3], content)

    def test_hy36_quote_and_submission_use_same_options_for_all_inputs(self):
        image = self.root / "cup.png"
        image.write_bytes(PNG)
        encoded = base64.b64encode(PNG).decode("ascii")
        views = ("front", "back", "left", "right", "top", "bottom", "left_front", "right_front")
        with fake_api() as (root, requests, _):
            for model, (mode, source, extra) in product(HUNYUAN_36, [
                ("text", {"prompt": "Round ceramic cup"}, []),
                ("image", {"image_url": "https://example.com/cup.png"}, []),
                ("image", {"image_base64": encoded}, []),
                ("image", {}, ["--image-file", str(image)]),
                ("multiview", {"image_views": {v: f"https://example.com/{v}.png" for v in views}}, []),
            ]):
                for options in (None, {"generate_type": "Normal", "face_count": 2000000},
                                {"generate_type": "Geometry", "face_count": 1000}, {"face_count": 12001}):
                    with self.subTest(model=model, mode=mode, source=list(source), options=options):
                        settings = {"model": model, "texture": False}
                        if options is not None:
                            settings["options"] = options
                        payload = {**settings, **source}
                        self.request.write_text(json.dumps(payload))
                        args = ["--request", str(self.request), *extra]
                        code, result, _ = invoke(["quote", *args], root=root)
                        self.assertEqual(code, 0, result)
                        self.assertEqual(requests[-1][1], "/v1/3d/quote")
                        self.assertEqual(requests[-1][3], {**settings, "mode": mode})
                        code, result, _ = invoke(["create", *args, "--confirm-paid"], root=root)
                        self.assertEqual(code, 0, result)
                        expected = {**payload, "image_base64": encoded} if extra else payload
                        self.assertEqual(requests[-1][1], "/v1/3d/generations")
                        self.assertEqual(requests[-1][3], expected)

    def test_hy36_flash_preserves_exact_budget_and_never_retries_an_uncertain_purchase(self):
        payload = {"model": "hy-3d-3.6-flash", "texture": False, "prompt": "Round ceramic cup"}
        self.request.write_text(json.dumps(payload))
        args = ["run", "--request", str(self.request), "--max-price-rmb", "3.168",
                "--idempotency-key", "flash-cup"]
        with patch.object(cli, "request_json", side_effect=AssertionError("unexpected request")):
            self.assertEqual(invoke(args)[0], 1)
            code, preview, _ = invoke([*args, "--dry-run"])
            self.assertEqual(code, 0, preview)
            self.assertEqual(preview["payload"], payload)
            self.assertEqual(preview["max_price_rmb"], "3.168")
        for status, name, action in ((409, "price_changed", "new quote"), (503, "submission_unknown", "lookup")):
            failure = cli.OperationError("failed", status=status, detail={"error": {"code": name}})
            with self.subTest(name=name), patch.object(cli, "request_json", side_effect=failure) as send:
                code, result, _ = invoke([*args, "--confirm-paid"])
                self.assertEqual((code, send.call_count), (1, 1))
                self.assertEqual(send.call_args.kwargs["payload"], payload)
                self.assertEqual(send.call_args.kwargs["max_price_rmb"], "3.168")
                self.assertEqual(result["idempotency_key"], "flash-cup")
                self.assertIn(action, result["recovery_action"])

    def test_retired_hunyuan_models_and_operations_do_not_submit(self):
        retired = [{"model": name, "prompt": "cup"} for name in ("hy-3d-3.0", "hy-3d-3.1", "hy-3d-express")]
        retired.extend([
            {"operation": "hy-3d-uv", "asset_id": "asset"},
            {"operation": "hy-3d-texture", "asset_id": "asset", "image_url": "https://example.com/cup.png"},
            {"operation": "hy-3d-retopology", "asset_id": "asset", "options": {"face_level": "low"}},
        ])
        with patch.object(cli, "request_json", side_effect=AssertionError("retired task reached network")):
            for payload in retired:
                with self.subTest(payload=payload):
                    self.request.write_text(json.dumps(payload))
                    for command in (["quote"], ["create", "--confirm-paid"], ["run", "--dry-run"]):
                        code, result, _ = invoke([*command, "--request", str(self.request)])
                        self.assertEqual(code, 1, result)
                        self.assertIn("is retired", result["error"]["message"])
                        self.assertIn("poll", result["error"]["message"])

    def test_hy36_rejects_unknown_modes_fields_invalid_faces_and_combined_inputs(self):
        url = "https://example.com/cup.png"
        image = self.root / "cup.png"
        image.write_bytes(PNG)
        invalid = [
            ({}, []),
            ({"image_url": "  "}, []),
            ({"image_url": url, "texture": True}, []),
            ({"image_views": {"front": url, "diagonal": url}}, []),
            ({"image_url": url, "prompt": ["cup"]}, []),
            ({"image_url": url, "prompt": "茶" * 1025}, []),
            ({"image_views": {"front": url}}, []),
            ({"image_views": {"left": url, "back": url}}, []),
            ({"image_url": url, "image_views": {"front": url, "top": url}}, []),
            ({"image_url": url, "image_base64": "AAAA"}, []),
            ({"image_url": url}, ["--image-file", str(image)]),
            ({"prompt": "cup"}, ["--image-file", str(image)]),
            ({"image_url": url, "prompt": "cup", "options": {"generate_type": "Geometry"}}, []),
        ]
        invalid.extend(({"image_url": url, "options": options}, []) for options in [
            {"generate_type": "Sketch"}, {"generate_type": "LowPoly"}, {"generate_type": "geometry"},
            {"texture_quality": "4k"}, {"pbr": True}, {"face_limit": 2000}, {"polygon_type": "triangle"},
            *({"face_count": value} for value in (999, 2000001, True, 1000.0, "1000")),
        ])
        with patch.object(cli, "request_json", side_effect=AssertionError("invalid request reached network")):
            for model, (fields, extra) in product(HUNYUAN_36, invalid):
                with self.subTest(model=model, fields=fields, file=bool(extra)):
                    self.request.write_text(json.dumps({"model": model, **fields}))
                    for command in (["quote"], ["create", "--confirm-paid"], ["run", "--dry-run"]):
                        code, result, _ = invoke([*command, "--request", str(self.request), *extra])
                        self.assertEqual(code, 1, result)

    def test_local_image_quote_preserves_options_and_omits_image_bytes(self):
        self.request.write_text(json.dumps({"model": "tripo-p2", "texture": True, "options": {"delight": True}}))
        image = self.root / "input.png"
        image.write_bytes(PNG)
        with fake_api() as (root, requests, _):
            code, result, _ = invoke(["quote", "--request", str(self.request), "--image-file", str(image)], root=root)
        self.assertEqual(code, 0, result)
        self.assertEqual(result["price_rmb"], 1.25)
        self.assertEqual(requests[0][3], {"model": "tripo-p2", "mode": "image", "texture": True, "options": {"delight": True}})
        self.assertEqual(requests[0][2]["Authorization"], "Bearer test-account-key")

    def test_multiview_quote_infers_mode(self):
        self.request.write_text(json.dumps({"model": "hy-3d-3.6", "image_views": {"front": "https://example.com/front.png", "back": "https://example.com/back.png"}, "texture": False, "options": {"face_count": 50000}}))
        with fake_api() as (root, requests, _):
            code, _, _ = invoke(["quote", "--request", str(self.request)], root=root)
        self.assertEqual(code, 0)
        self.assertEqual(requests[0][3]["mode"], "multiview")
        self.assertEqual(requests[0][3]["options"], {"face_count": 50000})

    def test_local_image_dry_run_redacts_base64_and_validates_conflicts(self):
        self.request.write_text('{"model":"hy-3d-3.6","texture":false}')
        image = self.root / "input.png"
        image.write_bytes(PNG)
        with patch.object(cli, "request_json", side_effect=AssertionError("no network")):
            code, result, _ = invoke(["create", "--request", str(self.request), "--image-file", str(image), "--dry-run"])
        self.assertEqual(code, 0)
        self.assertEqual(result["payload"]["image_base64"], "<base64 image>")
        self.request.write_text('{"model":"hy-3d-3.6","prompt":"conflict"}')
        code, result, _ = invoke(["create", "--request", str(self.request), "--image-file", str(image), "--dry-run"])
        self.assertEqual(code, 1)
        self.assertIn("another input", result["error"]["message"])

    def test_reference_image_dimensions_before_quote_or_submission(self):
        tiny = base64.b64decode(
            "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAMCAgICAgMCAgIDAwMDBAYEBAQEBAgGBgUGCQgKCgkICQ"
            "kKDA8MCgsOCwkJDRENDg8QEBEQCgwSExIQEw8QEBD/wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAA"
            "AAAAAAAAA//EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AJ//Z"
        )  # 1 × 1 JPEG with metadata preceding the frame
        path = self.root / "tiny.jpg"
        path.write_bytes(tiny)
        inline = "data:image/jpeg;base64," + base64.b64encode(tiny).decode()
        with patch.object(cli, "request_json", side_effect=AssertionError("no network")):
            for model in (*HUNYUAN_36, "tripo-h3.1", "tripo-h3.5"):
                for fields, extra in (({"image_base64": inline}, []), ({}, ["--image-file", str(path)])):
                    self.request.write_text(json.dumps({"model": model, **fields}))
                    for command in (["quote"], ["create", "--confirm-paid"], ["run", "--dry-run"]):
                        with self.subTest(model=model, command=command, extra=extra):
                            code, result, _ = invoke([*command, "--request", str(self.request), *extra])
                            self.assertEqual(code, 1, result)
                            self.assertIn("1×1", result["error"]["message"])
                            self.assertIn("128" if model.startswith("hy-") else "256", result["error"]["message"])
                cli.validate_image(PNG, model)
            for model in ("tripo-p1", "tripo-p2"):
                cli.validate_image(tiny, model)

    def test_reference_dimensions_match_server_resize_and_pixel_limits(self):
        for model, minimum, threshold in (("tripo-h3.5", 256, 10 << 20), ("hy-3d-3.6", 128, 8 << 20)):
            with self.subTest(model=model):
                cli.validate_image_dimensions(model, minimum, 5000, threshold)
                with self.assertRaises(ValueError):
                    cli.validate_image_dimensions(model, minimum - 1, 5000, threshold)
                with self.assertRaises(ValueError):
                    cli.validate_image_dimensions(model, 5001, 1024, threshold)
                cli.validate_image_dimensions(model, 5001, 1024, threshold + 1)
                with self.assertRaisesRegex(ValueError, "1536×92"):
                    cli.validate_image_dimensions(model, 5001, 300, threshold + 1)
        cli.validate_image_dimensions("tripo-p1", 8000, 5000, 100)
        for model in ("tripo-p2", "tripo-h3.1", "hy-3d-3.6"):
            with self.assertRaises(ValueError):
                cli.validate_image_dimensions(model, 8001, 5000, 11 << 20)

    def test_preflight_rejects_ignored_options_and_invalid_generation_shapes(self):
        base = {"model": "tripo-p2", "prompt": "cup"}
        invalid = [
            {"model": "unknown"}, {"temperature": 1}, {"texture": "false"}, {"prompt": 1},
            {"prompt": "  "}, {"prompt": "茶" * 1025}, {"options": []}, {"options": {"quad": "false"}},
            {"options": {"quad": True, "face_limit": 25001}}, {"options": {"delight": True}},
            {"model": "tripo-h3.5", "options": {"quad": True}},
            {"model": "tripo-h3.1", "options": {"generate_parts": True, "quad": True}},
            {"model": "hy-3d-3.6", "options": {"polygon_type": "quadrilateral"}},
            {"model": "hy-3d-3.6", "texture": True},
        ]
        for model in ("tripo-h3.1", "tripo-h3.5", "tripo-p1", "tripo-p2"):
            invalid.append({"model": model, "options": {"generate_type": "LowPoly", "polygon_type": "quadrilateral"}})
        url = "https://assets.example.test/cup.jpg"
        images = [
            {"image_views": {"front": url}}, {"image_url": 42}, {"image_url": "http://localhost/a"},
            {"image_url": "https://assets.example.test:443/cup.jpg"}, {"image_url": url + "#section"},
            {"image_url": "https://bad host.example.test/cup.jpg"}, {"image_url": url + "%ge"},
            {"image_url": "https://bad\thost.example.test/cup.jpg"},
            {"image_views": {"front": url, "left": "https://assets.example.test/%ge"}},
            {"image_base64": base64.b64encode(PNG[:8]).decode()},
            {"image_views": {"front": url, "top": url}}, {"image_views": {"left": url, "back": url}},
            {"image_base64": "invalid"}, {"image_views": [url, url]},
            {"image_views": {"front": url, "diagonal": url}, "model": "hy-3d-3.6"},
        ]
        with patch.object(cli, "request_json", side_effect=AssertionError):
            for payload in [*({**base, **v} for v in invalid), *({"model": "tripo-p2", **v} for v in images)]:
                self.request.write_text(json.dumps(payload))
                for args in (["quote"], ["run", "--dry-run"], ["create", "--confirm-paid"]):
                    with self.subTest(payload=payload, command=args[0]):
                        self.assertEqual(invoke([*args, "--request", str(self.request)])[0], 1)

    def test_legacy_blank_optional_input_fields_remain_usable(self):
        url = "https://assets.example.test/blue%20cup.jpg?signature=abc%2Bdef%3D"
        for fields, expected in [
            ({"prompt": " ", "image_url": url}, {"image_url": url}),
            ({"prompt": "cup", "image_url": ""}, {"prompt": "cup"}),
        ]:
            self.request.write_text(json.dumps({"model": "tripo-p2", **fields}))
            code, result, _ = invoke(["create", "--request", str(self.request), "--dry-run"])
            self.assertEqual(code, 0, result)
            self.assertEqual(result["payload"], {"model": "tripo-p2", **expected})

    def test_reject_null_and_duplicate_fields_before_quote_or_payment(self):
        with patch.object(cli, "request_json", side_effect=AssertionError):
            for field in ("texture", "image_base64", "image_views", "options"):
                self.request.write_text(json.dumps({"model": "tripo-h3.1", "prompt": "cup", field: None}))
                for command in (["quote"], ["create", "--confirm-paid"], ["run", "--dry-run"]):
                    self.assertEqual(invoke([*command, "--request", str(self.request)])[0], 1)
            for request in (
                '{"model":"tripo-h3.1","prompt":"cup","options":{"face_limit":null}}',
                '{"model":"tripo-h3.1","prompt":"cup","texture":false,"texture":true}',
                '{"operation":"hy-3d-rigging","source_task_id":"3d_a","source_task_id":"3d_b"}',
            ):
                self.request.write_text(request)
                self.assertEqual(invoke(["create", "--request", str(self.request), "--confirm-paid"])[0], 1)

    def test_empty_generation_options_are_omitted_in_quote_and_creation(self):
        for model in cli.MODEL_OPTIONS:
            self.request.write_text(json.dumps({"model": model, "prompt": "cup", "options": {}}))
            with patch.object(cli, "request_json", return_value={"price_rmb": 3}) as quote:
                self.assertEqual(invoke(["quote", "--request", str(self.request)])[0], 0)
                self.assertNotIn("options", quote.call_args.kwargs["payload"])
            code, result, _ = invoke(["run", "--request", str(self.request), "--dry-run"])
            self.assertEqual(code, 0, result)
            self.assertNotIn("options", result["payload"])

    def test_eight_views_obey_generation_payload_limit_before_payment(self):
        views = ("front", "back", "left", "right", "top", "bottom", "left_front", "right_front")
        payload = {"model": "hy-3d-3.6", "image_views": {
            view: "https://example.com/?".ljust(8192, "x") for view in views}}
        over = len(json.dumps(payload).encode()) - (64 << 10)
        for delta in (0, 1):
            payload["image_views"]["front"] = "https://example.com/?".ljust(8192 - over + delta, "x")
            self.request.write_text(json.dumps(payload))
            with patch.object(cli, "request_json", return_value={"id": "3d_view", "status": "processing"}) as send:
                code, result, _ = invoke(["create", "--request", str(self.request), "--confirm-paid"])
                self.assertEqual(code, delta, result)
                self.assertEqual(send.call_count, 1 - delta)
                if not delta:
                    self.assertEqual(send.call_args.kwargs["payload"], payload)

    def test_output_extension_checked_before_submission_including_quad_and_conversion(self):
        source = {"source_task_id": "3d_completed"}
        with patch.object(cli, "request_json", side_effect=AssertionError):
            for payload, bad, good in [
                ({"model": "tripo-p2", "prompt": "cup", "options": {"quad": True}}, "glb", "fbx"),
                ({"model": "tripo-h3.1", "prompt": "cup"}, "fbx", "glb"),
                ({"operation": "tripo-3d-rigging", **source, "out_format": "fbx"}, "glb", "fbx"),
                ({"operation": "hy-3d-format", **source, "options": {"format": "MP4"}}, "glb", "mp4"),
                ({"operation": "hy-3d-rigging", **source}, "gif", "obj"),
                ({"operation": "tripo-3d-format", **source, "options": {"format": "obj"}}, "fbx", "zip"),
                ({"operation": "tripo-3d-format", **source, "options": {"format": "gltf"}}, "obj", "glb"),
            ]:
                self.request.write_text(json.dumps(payload))
                args = ["run", "--request", str(self.request), "--output"]
                for flag in ("--dry-run", "--confirm-paid"):
                    self.assertEqual(invoke([*args, str(self.root / ("file." + bad)), flag])[0], 1)
                self.assertEqual(invoke([*args, str(self.root / ("file." + good)), "--dry-run"])[0], 0)

    def test_run_creates_once_polls_same_task_and_downloads_without_auth(self):
        output = self.root / "nested" / "model.glb"
        original_opener = urllib.request.build_opener

        with fake_api() as (root, requests, _):
            class DownloadOpener:
                def open(self, url, timeout):
                    self.assert_url = url
                    return urllib.request.urlopen(root + "/download.glb", timeout=timeout)

            def opener(*handlers):
                if handlers and handlers[0] is cli.AssetRedirect:
                    return DownloadOpener()
                return original_opener(*handlers)

            with patch.object(cli.urllib.request, "build_opener", side_effect=opener):
                code, result, progress = invoke(["run", "--request", str(self.request), "--confirm-paid", "--idempotency-key", "caller-key", "--interval", "0.001", "--output", str(output)], root=root)
        self.assertEqual(code, 0, result)
        self.assertEqual(output.read_bytes(), make_glb())
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["output"], str(output))
        self.assertIn("3d_same_task", progress)
        creates = [request for request in requests if request[0] == "POST"]
        self.assertEqual(len(creates), 1)
        self.assertEqual(creates[0][2]["Idempotency-Key"], "caller-key")
        downloads = [request for request in requests if request[1].endswith("download.glb")]
        self.assertEqual(len(downloads), 1)
        self.assertNotIn("Authorization", downloads[0][2])

    def test_paid_flag_and_existing_output_are_checked_before_network(self):
        output = self.root / "existing.glb"
        output.write_bytes(b"old")
        with patch.object(cli, "request_json", side_effect=AssertionError("no network")):
            code, _, _ = invoke(["create", "--request", str(self.request)])
            self.assertEqual(code, 1)
            code, _, _ = invoke(["run", "--request", str(self.request), "--confirm-paid", "--output", str(output)])
        self.assertEqual(code, 1)
        self.assertEqual(output.read_bytes(), b"old")

    def test_local_or_synchronous_rejections_do_not_claim_uncertain_submission(self):
        code, result, _ = invoke(["create", "--request", str(self.request)])
        self.assertEqual(code, 1)
        self.assertNotIn("recovery_action", result)
        for status in (400, 401, 402):
            with self.subTest(status=status), patch.object(cli, "request_json", side_effect=cli.OperationError("rejected", status=status)):
                code, result, _ = invoke(["create", "--request", str(self.request), "--confirm-paid"])
            self.assertEqual(code, 1)
            self.assertNotIn("recovery_action", result)

    def test_conflicts_and_unavailable_cases_are_distinguished_by_error_code(self):
        for status, name, expected in [
            (409, "idempotency_conflict", "original request"),
            (409, "price_changed", "new quote"),
            (409, "animation_source_unavailable", "animation source"),
            (409, "other", "contact support"),
            (503, "generation_unavailable", "not accepted"),
            (503, "other", "lookup"),
        ]:
            failure = cli.OperationError("rejected", status=status, detail={"error": {"code": name}})
            with self.subTest(name=name), patch.object(cli, "request_json", side_effect=failure) as request:
                code, result, _ = invoke(["create", "--request", str(self.request), "--confirm-paid"])
            self.assertEqual(code, 1)
            self.assertEqual(request.call_count, 1)
            self.assertIn(expected, result["recovery_action"])
            if name != "idempotency_conflict":
                self.assertNotIn("original request", result["recovery_action"])

    def test_explicit_blank_or_invalid_key_never_generates_a_replacement(self):
        with patch.object(cli, "request_json", side_effect=AssertionError), patch.object(cli.uuid, "uuid4", side_effect=AssertionError):
            for value in ("", "    ", "\t", "non-ascii-茶", "a" * 129, "key\n"):
                for cmd in (["run", "--request", str(self.request), "--dry-run"],
                            ["create", "--request", str(self.request), "--confirm-paid"], ["lookup"]):
                    code, result, _ = invoke([*cmd, "--idempotency-key", value])
                    self.assertEqual(code, 1)
                    self.assertIn("idempotency", result["error"]["message"])
                    self.assertNotIn("idempotency_key", result)

    def test_duplicate_safeguards_and_incompatible_flags_rejected_in_dry_run_and_create(self):
        with patch.object(cli, "request_json", side_effect=AssertionError):
            for args in (["--idempotency-key", "", "--idempotency-key", "replacement"],
                         ["--max-price-rmb", "1", "--max-price-rmb", "2"], ["--confirm-check"]):
                for flags in (["--dry-run"], [] if "--confirm-check" in args else ["--confirm-paid"]):
                    code, _, _ = invoke(["create", "--request", str(self.request), *args, *flags])
                    self.assertEqual(code, 1)

    def test_lookup_sends_only_key_and_empty_object_and_never_creates(self):
        args = ["lookup", "--idempotency-key", "recover-key"]
        with patch.dict(os.environ, {}, clear=True), patch.object(cli, "request_json", side_effect=AssertionError):
            preview = io.StringIO()
            with redirect_stdout(preview):
                self.assertEqual(cli.main([*args, "--dry-run"]), 0)
            self.assertEqual(json.loads(preview.getvalue()), {
                "dry_run": True, "method": "POST", "url": "https://api.icodeeasy.ai/v1/3d/tasks/lookup",
                "idempotency_key": "recover-key", "payload": {},
            })
        with fake_api() as (root, requests, _):
            code, result, _ = invoke(args, root=root)
            self.assertEqual(code, 0, result)
            self.assertEqual(result["id"], "3d_same_task")
            self.assertEqual(result["idempotency_key"], "recover-key")
            self.assertEqual(len(requests), 1)
            self.assertEqual(requests[0][:2], ("POST", "/v1/3d/tasks/lookup"))
            self.assertEqual(requests[0][2]["Idempotency-Key"], "recover-key")
            self.assertNotIn("X-Max-Price-Rmb", requests[0][2])
            self.assertEqual(requests[0][3], {})
        for status in (403, 404, 503):
            with patch.object(cli, "request_json", side_effect=cli.OperationError("lookup failed", status=status)) as request:
                code, result, _ = invoke(args)
            self.assertEqual(code, 1)
            self.assertEqual(request.call_count, 1)
            self.assertEqual(result["idempotency_key"], "recover-key")
            self.assertIn("lookup", result["recovery_action"])
            self.assertIn("do not", result["recovery_action"])

    def test_max_price_is_validated_and_sent_only_on_paid_submission(self):
        args = ["--request", str(self.request), "--max-price-rmb"]
        with patch.object(cli, "request_json", side_effect=AssertionError):
            for value in ("", "0", "-1", "NaN", "inf", "1_0", "1.2\n", "无"):
                for flag in ("--dry-run", "--confirm-paid"):
                    self.assertEqual(invoke(["create", *args, value, flag])[0], 1)
            code, result, _ = invoke(["run", *args, "1.250", "--dry-run"])
            self.assertEqual(code, 0)
            self.assertEqual(result["max_price_rmb"], "1.250")
            self.assertNotIn("max_price_rmb", result["payload"])
        with fake_api() as (root, requests, states):
            for payload in ({"model": "tripo-p2", "prompt": "cup"},
                            {"operation": "tripo-3d-rigging", "asset_id": "asset_a"},
                            {"operation": "hy-3d-rigging", "asset_id": "asset_a"}):
                self.request.write_text(json.dumps(payload))
                states[:] = ["completed"]
                requests.clear()
                self.assertEqual(invoke(["run", *args, "1.250", "--confirm-paid"], root=root)[0], 0)
                self.assertEqual(requests[0][2]["X-Max-Price-Rmb"], "1.250")
                self.assertNotIn("max_price_rmb", requests[0][3])
                self.assertNotIn("X-Max-Price-Rmb", requests[1][2])
            self.request.write_text(json.dumps({"operation": "tripo-3d-rigging-check", "asset_id": "asset_a"}))
            requests.clear()
            self.assertEqual(invoke(["create", *args, "1", "--confirm-check"], root=root)[0], 1)
            self.assertEqual(requests, [])

    def test_uncertain_submission_keeps_key_and_never_retries(self):
        with patch.object(cli, "request_json", side_effect=cli.OperationError("connection lost")) as request:
            code, result, _ = invoke(["create", "--request", str(self.request), "--confirm-paid", "--idempotency-key", "recover-key"])
        self.assertEqual(code, 1)
        self.assertEqual(request.call_count, 1)
        self.assertEqual(result["idempotency_key"], "recover-key")
        self.assertIn("lookup", result["recovery_action"])

    def test_download_failure_preserves_completed_task(self):
        with fake_api() as (root, requests, states), patch.object(cli, "download", side_effect=cli.OperationError("asset unavailable")):
            states[:] = ["completed"]
            code, result, _ = invoke(["run", "--request", str(self.request), "--confirm-paid", "--output", str(self.root / "asset.glb")], root=root)
        self.assertEqual(code, 1)
        self.assertEqual(result["task_id"], "3d_same_task")
        self.assertEqual(result["task"]["status"], "completed")
        self.assertEqual(result["error"]["stage"], "download")
        self.assertEqual(len([r for r in requests if r[0] == "POST"]), 1)

    def test_failed_and_submission_unknown_tasks_exit_without_recreating(self):
        for state in ("failed", "submission_unknown"):
            with self.subTest(state=state), fake_api() as (root, requests, states):
                states[:] = [state]
                code, result, _ = invoke(["poll", "3d_same_task", "--wait"], root=root)
            self.assertEqual(code, 1)
            self.assertEqual(result["status"], state)
            self.assertEqual(len(requests), 1)

    def test_run_honors_terminal_create_or_idempotent_replay_response(self):
        for status in ("failed", "submission_unknown", "completed"):
            with self.subTest(status=status), patch.object(cli, "request_json", return_value={"id": "3d_same_task", "status": status}) as request:
                code, result, _ = invoke(["run", "--request", str(self.request), "--confirm-paid"])
            self.assertEqual(code, 0 if status == "completed" else 1)
            self.assertEqual(result["status"], status)
            self.assertEqual(request.call_count, 1)

    def test_incomplete_and_terminal_tasks_do_not_recommend_download(self):
        for status, expected in (("failed", "failed"), ("submission_unknown", "support"), ("processing", "poll"),
                                 ("queued", "poll"), ("completed", "riggable")):
            task = {"id": "3d_same_task", "status": status}
            if status == "completed":
                task.update({"model": "tripo-3d-rigging-check", "riggable": True})
            with self.subTest(status=status), patch.object(cli, "request_json", return_value=task):
                code, result, _ = invoke(["download", task["id"], "--output", str(self.root / "output.glb")])
                self.assertEqual(code, 1)
                self.assertIn(expected, result["recovery_action"])
                self.assertNotIn("download", result["recovery_action"])
                self.assertEqual(result["task"], task)

    def test_invalid_download_never_replaces_existing_output(self):
        glb = make_glb()
        for fmt, extension, body, content_type in [
            ("glb", "glb", b"<html>error</html>", "application/octet-stream"),
            ("glb", "glb", glb, "text/html; charset=utf-8"),
            ("glb", "glb", glb[:-2], ""), ("glb", "glb", make_glb(b"["), ""),
            ("glb", "fbx", glb, ""), ("fbx", "fbx", glb, ""), ("fbx", "glb", glb, ""),
            ("fbx", "fbx", b"Kaydara FBX Binary  \0\x1a\0", ""),
            ("fbx", "fbx", make_fbx(7500, empty=True), ""),
            ("gltf", "gltf", b'{"error":"not found"}', ""), ("zip", "zip", archive({"readme": b"ok"}), ""),
            ("zip", "zip", archive({"cup.obj": b"<html>wrong</html>"}), ""),
            ("3mf", "3mf", b"not a zip", ""), ("gif", "gif", b"not a gif", ""),
            ("mp4", "mp4", glb, ""), ("stl", "stl", glb, ""),
            ("mp4", "mp4", b"\0\0\0\x10ftypavif0000\0\0\0\x0cmdatdata", ""),
        ]:
            destination = self.root / ("model." + extension)
            destination.write_bytes(b"existing")
            task = {"id": "3d_test", "status": "completed", "asset_url": "https://assets.example.test/file", "asset_format": fmt}
            response = io.BytesIO(body)
            response.headers = {"Content-Type": content_type}
            with self.subTest(fmt=fmt, extension=extension, prefix=body[:20]), patch.object(cli.urllib.request, "build_opener") as opener:
                opener.return_value.open.return_value = response
                with patch.object(cli, "request_json", return_value=task):
                    code, result, _ = invoke(["download", "3d_test", "--overwrite", "--output", str(destination)])
                self.assertEqual(code, 1, result)
                self.assertNotIn("output", result)
                self.assertNotIn("retry download", result["recovery_action"])
                self.assertEqual(destination.read_bytes(), b"existing")
                self.assertEqual(list(self.root.glob("*.part")), [])

    def test_an_obj_conversion_cannot_be_satisfied_by_a_zip_of_glb_files(self):
        payload = archive({"cup.glb": make_glb()})
        for model in ("hy-3d-format", "tripo-3d-format", "hy-3d-component"):
            task = {"status": "completed", "model": model, "asset_url": "https://assets.example.test/cup.zip"}
            destination = self.root / (model + ".zip")
            response = io.BytesIO(payload)
            response.headers = {}
            with self.subTest(model=model), patch.object(cli.urllib.request, "build_opener") as opener:
                opener.return_value.open.return_value = response
                if model == "hy-3d-component":
                    cli.download(task, str(destination), 1, overwrite=False)
                    self.assertEqual(destination.read_bytes(), payload)
                else:
                    with self.assertRaises(cli.AssetFormatError):
                        cli.download(task, str(destination), 1, overwrite=False)
                    self.assertFalse(destination.exists())

    def test_partial_response_and_mismatched_metadata_never_write_a_model(self):
        task = {"id": "3d_test", "status": "completed", "asset_url": "https://assets.example.test/cup.glb?signed=true"}
        destination = self.root / "cup.glb"
        with patch.object(cli.urllib.request, "build_opener") as opener:
            with self.assertRaises(cli.AssetFormatError):
                cli.download({**task, "asset_format": "fbx"}, str(destination), 1, overwrite=False)
            opener.assert_not_called()
            response = io.BytesIO(make_glb())
            response.status = 206
            response.headers = {}
            opener.return_value.open.return_value = response
            with self.assertRaises(cli.OperationError):
                cli.download(task, str(destination), 1, overwrite=False)
        self.assertFalse(destination.exists())
        self.assertEqual(list(self.root.glob("*.part")), [])

    def test_valid_formats_are_saved_with_their_actual_suffix(self):
        obj = b"v 1 2 3\nv 0 1 2\nv 2 2 2\nf 1 2 3\n"
        for fmt, body in [
            ("glb", make_glb()), ("fbx", b"; FBX 7.5.0 project file\nFBXHeaderExtension: {\n FBXVersion: 7500\n}\n"),
            ("fbx", make_fbx(7400)), ("fbx", make_fbx(7500)),
            ("fbx", make_fbx(7500)[:-16] + bytes(16) + make_fbx(7500)[-16:]),
            ("mp4", b"\0\0\0\x10ftypisom0000\0\0\0\x0cmoovdata\0\0\0\x0cmdatdata"),
            ("gltf", json.dumps(triangle_manifest(TRIANGLE_URI)).encode()), ("obj", obj), ("zip", archive({"mesh/cup.OBJ": obj})),
            ("3mf", archive({"[Content_Types].xml": b"xml", "_rels/.rels": b"xml", "3D/cup.MODEL": b"xml"})),
            ("usdz", archive({"cup.usda": b"#usda 1.0\n"})),
        ]:
            response = io.BytesIO(body)
            response.headers = {"Content-Type": "application/octet-stream"}
            destination = self.root / ("model." + fmt)
            task = {"status": "completed", "asset_url": "https://assets.example.test/file", "asset_format": fmt.upper()}
            with self.subTest(fmt=fmt), patch.object(cli.urllib.request, "build_opener") as opener:
                opener.return_value.open.return_value = response
                self.assertEqual(cli.download(task, str(destination), 1, overwrite=False), str(destination))
            self.assertEqual(destination.read_bytes(), body)
            destination.unlink()

    def test_truncated_download_keeps_destination_and_cleans_partial_file(self):
        response = io.BytesIO(b"ten-bytes!")
        response.headers = {"Content-Length": "100"}
        destination = self.root / "model.glb"
        destination.write_bytes(b"existing")
        task = {"id": "3d_same_task", "status": "completed", "asset_url": "https://cdn.example/model.glb"}
        with patch.object(cli.urllib.request, "build_opener") as opener:
            opener.return_value.open.return_value = response
            with self.assertRaisesRegex(cli.OperationError, "truncated"):
                cli.download(task, str(destination), 1, overwrite=True)
        self.assertEqual(destination.read_bytes(), b"existing")
        self.assertEqual(list(self.root.glob("*.part")), [])

    def test_incomplete_json_response_keeps_submission_key(self):
        with patch.object(cli.urllib.request, "build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.read.side_effect = http.client.IncompleteRead(b'{"id":', 100)
            code, result, _ = invoke(["create", "--request", str(self.request), "--confirm-paid", "--idempotency-key", "recover-key"])
        self.assertEqual(code, 1)
        self.assertEqual(result["idempotency_key"], "recover-key")
        self.assertEqual(result["error"]["stage"], "create")
        self.assertIn("lookup", result["recovery_action"])

    def test_incomplete_error_response_keeps_http_status_and_submission_key(self):
        with patch.object(cli.urllib.request, "build_opener") as opener:
            body = unittest.mock.Mock()
            body.read.side_effect = http.client.IncompleteRead(b'{"error":', 100)
            opener.return_value.open.side_effect = urllib.error.HTTPError(
                "https://api.icodeeasy.ai", 502, "bad gateway", {}, body
            )
            code, result, _ = invoke([
                "create", "--request", str(self.request), "--confirm-paid",
                "--idempotency-key", "recover-key",
            ])
        self.assertEqual(code, 1)
        self.assertEqual(result["idempotency_key"], "recover-key")
        self.assertEqual(result["error"]["http_status"], 502)
        self.assertIn("lookup", result["recovery_action"])

    def test_server_error_redacts_echoed_api_key(self):
        failure = urllib.error.HTTPError("https://api.icodeeasy.ai", 401, "unauthorized", {}, io.BytesIO(b'{"error":{"message":"rejected test-account-key"}}'))
        with patch.object(cli.urllib.request, "build_opener") as opener:
            opener.return_value.open.side_effect = failure
            code, result, _ = invoke(["models"])
        self.assertEqual(code, 1)
        self.assertNotIn("test-account-key", json.dumps(result))
        self.assertIn("<redacted>", json.dumps(result))

    def test_poll_timeout_keeps_task_id_for_recovery(self):
        with fake_api() as (root, requests, states):
            states[:] = ["processing"] * 10
            code, result, _ = invoke(["poll", "3d_same_task", "--wait", "--interval", "0.001", "--max-wait", "0.002"], root=root)
        self.assertEqual(code, 1)
        self.assertEqual(result["task_id"], "3d_same_task")
        self.assertTrue(all(r[0] == "GET" for r in requests))

    def test_poll_budget_caps_each_request_and_stops_before_extra_get(self):
        now = [0.0]
        timeouts = []

        def response(url, key, timeout):
            timeouts.append(timeout)
            now[0] += 0.25
            return {"id": "3d_one", "status": "processing"}

        def sleep(seconds):
            now[0] += seconds

        with patch.object(cli.time, "monotonic", side_effect=lambda: now[0]), patch.object(
            cli.time, "sleep", side_effect=sleep
        ), patch.object(cli, "request_json", side_effect=response):
            code, result, _ = invoke(["--timeout", "1", "poll", "3d_one", "--wait", "--max-wait", "1.5", "--interval", "0.75"])
        self.assertEqual(code, 1)
        self.assertEqual(timeouts, [1, 0.5])
        self.assertEqual(now[0], 1.5)
        self.assertEqual(result["task_id"], "3d_one")
        self.assertIn("poll", result["recovery_action"])

    def test_poll_budget_expires_while_read_is_still_blocked(self):
        release, finished = threading.Event(), threading.Event()

        def slow_response(*args):
            release.wait(2)
            finished.set()
            return {"id": "3d_one", "status": "completed"}

        try:
            with patch.object(cli, "request_json", side_effect=slow_response) as send:
                code, result, _ = invoke(["poll", "3d_one", "--wait", "--max-wait", "0.1"])
                self.assertEqual((code, send.call_count), (1, 1))
                self.assertEqual(result["task_id"], "3d_one")
                self.assertIn("timed out", result["error"]["message"])
                self.assertFalse(finished.is_set())
        finally:
            release.set()
        self.assertTrue(finished.wait(1))

    def test_interrupt_preserves_submission_key_and_known_task(self):
        for command in ("create", "run"):
            with self.subTest(command=command), patch.object(cli, "request_json", side_effect=KeyboardInterrupt) as send:
                code, result, progress = invoke([command, "--request", str(self.request), "--confirm-paid"])
            self.assertEqual(code, 130)
            self.assertEqual(send.call_count, 1)
            self.assertEqual(result["idempotency_key"], send.call_args.kwargs["idempotency_key"])
            self.assertEqual(result["idempotency_key"], json.loads(progress)["idempotency_key"])
            self.assertIn("lookup", result["recovery_action"])
        task = {"id": "3d_one", "status": "processing"}
        with patch.object(cli, "request_json", side_effect=[task, KeyboardInterrupt]) as send:
            code, result, _ = invoke(["run", "--request", str(self.request), "--confirm-paid", "--idempotency-key", "original"])
        self.assertEqual((code, send.call_count), (130, 2))
        self.assertEqual(result["task_id"], task["id"])
        self.assertEqual(result["idempotency_key"], "original")
        self.assertIn("poll", result["recovery_action"])

    def test_unavailable_signed_link_preserves_settlement_and_never_resubmits(self):
        task = {"id": "3d_one", "model": "tripo-p1", "status": "completed", "cost_rmb": 3, "asset_format": "glb"}
        for command in (["create", "--request", str(self.request), "--confirm-paid", "--idempotency-key", "original"],
                        ["lookup", "--idempotency-key", "original"], ["poll", "3d_one", "--wait"],
                        ["download", "3d_one", "--output", str(self.root / "one.glb")]):
            name = "submission_unknown" if command[0] == "create" else "download_unavailable"
            body = json.dumps({**task, "error": {"code": name}}).encode()
            failure = urllib.error.HTTPError("https://example.test", 503, "", {"Retry-After": "7"}, io.BytesIO(body))
            with self.subTest(command=command[0]), patch.object(cli.urllib.request, "build_opener") as opener:
                opener.return_value.open.side_effect = failure
                code, result, _ = invoke(command)
            self.assertEqual((code, opener.return_value.open.call_count), (1, 1))
            self.assertEqual(result["task_id"], task["id"])
            self.assertEqual(result["task"]["status"], "completed")
            self.assertEqual(result["task"]["cost_rmb"], 3)
            self.assertEqual(result["error"]["detail"]["error"]["code"], name)
            self.assertEqual(result["error"]["retry_after"], 7)
            self.assertIn("7 seconds", result["recovery_action"])
            self.assertIn("do not submit", result["recovery_action"])
            if "--idempotency-key" in command:
                self.assertEqual(result["idempotency_key"], "original")
        self.assertFalse((self.root / "one.glb").exists())

    def test_link_failure_does_not_replace_the_requested_task_with_another(self):
        detail = {"id": "3d_other", "status": "completed", "cost_rmb": 3, "error": {"code": "download_unavailable"}}
        with patch.object(cli, "request_json", side_effect=cli.OperationError("failed", status=503, detail=detail)):
            code, result, _ = invoke(["poll", "3d_one", "--wait"])
        self.assertEqual(code, 1)
        self.assertEqual(result["task_id"], "3d_one")
        self.assertNotIn("task", result)
        self.assertIn("poll", result["recovery_action"])

    def test_ambiguous_json_receipt_requires_lookup_without_following_an_id(self):
        for body in (b'{"id":"a","id":"b","status":"completed"}',
                     b'{"id":"a","status":"failed","status":"completed"}',
                     b'{"id":"a","status":"completed","error":{"code":"submission_unknown"}}'):
            with self.subTest(body=body), patch.object(cli.urllib.request, "build_opener") as opener:
                opener.return_value.open.return_value = io.BytesIO(body)
                code, result, _ = invoke(["run", "--request", str(self.request), "--confirm-paid", "--idempotency-key", "original"])
            self.assertEqual((code, opener.return_value.open.call_count), (1, 1))
            self.assertEqual(result["idempotency_key"], "original")
            self.assertNotIn("task_id", result)
            self.assertIn("lookup", result["recovery_action"])

    def test_api_redirect_does_not_forward_credentials(self):
        class RedirectHandler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                self.send_response(302)
                self.send_header("Location", "https://example.com/capture")
                self.end_headers()

        server = ThreadingHTTPServer(("127.0.0.1", 0), RedirectHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            code, result, _ = invoke(["models"], root=f"http://127.0.0.1:{server.server_port}")
            self.assertEqual(code, 1)
            self.assertEqual(result["error"]["http_status"], 302)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_official_backup_hosts_in_dry_run(self):
        for region in ("jp", "us", "sg", "hk"):
            root = f"https://{region}.icodeeasy.ai"
            with self.subTest(root=root):
                code, result, _ = invoke(["--base-url", root, "run", "--request", str(self.request), "--dry-run"])
                self.assertEqual(code, 0, result)
                self.assertEqual(result["url"], root + "/v1/3d/generations")

    def test_credentials_precedence_and_untrusted_origins(self):
        with patch.dict(os.environ, {"ICODEEASY_API_KEY": "account", "OPENAI_API_KEY": "openai", "ANTHROPIC_AUTH_TOKEN": "anthropic"}, clear=True):
            self.assertEqual(cli.api_key(), "account")
            del os.environ["ICODEEASY_API_KEY"]
            self.assertEqual(cli.api_key(), "openai")
        with patch.object(cli, "request_json", side_effect=AssertionError("no network")):
            for url in ("https://untrusted.example", "http://localhost:8000", "https://api.icodeeasy.ai@evil.example", "https://api.icodeeasy.ai/extra"):
                code, _, _ = invoke(["--base-url", url, "models"])
                self.assertEqual(code, 1)

    def test_asset_url_rejects_downgrade_and_private_hosts(self):
        for url in ("http://cdn.example/model.glb", "https://127.0.0.1/model.glb", "https://localhost/model.glb", "https://10.0.0.1/model.glb"):
            with self.subTest(url=url), self.assertRaises(cli.OperationError):
                cli.validate_asset_url(url)
        cli.validate_asset_url("https://cdn.example/model.glb?signature=abc")


if __name__ == "__main__":
    unittest.main()
