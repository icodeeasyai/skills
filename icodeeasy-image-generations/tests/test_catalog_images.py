"""Offline CLI and task recovery checks for the public image catalog."""
import contextlib
import io
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_generate_image import FakeAPI, image

ROOT = Path(__file__).resolve().parents[2]
REF = "https://example.test/reference.png"


class CatalogImages(unittest.TestCase):
    def invoke(self, model, *args, command="generate", dry=True):
        output = io.StringIO()
        with patch.object(image, "request_json") as network, patch.object(image, "resolve_api_key") as key:
            with contextlib.redirect_stdout(output):
                code = image.main([command, "--model", model, "--prompt", "A lighthouse", *args,
                                   *(["--dry-run"] if dry else []), "--json"])
            key.assert_not_called()
            network.assert_not_called()
        return code, json.loads(output.getvalue())

    def test_documented_examples_submit_the_exact_public_id_offline(self):
        with tempfile.TemporaryDirectory() as project:
            for model in image.IMAGE_PROFILES:
                with self.subTest(model=model):
                    directory = model.replace(".", "-") + "-icodeeasy"
                    body = (ROOT / directory / "SKILL.md").read_text(encoding="utf-8")
                    sample = body.split("```bash\n", 1)[1].split("\n```", 1)[0]
                    _, script, *args = shlex.split(sample.replace("\\\n", " "))
                    self.assertIn("--dry-run", args)
                    runner = ROOT / Path(script).relative_to("/absolute/path/to")
                    result = subprocess.check_output([sys.executable, str(runner), *args],
                                                     env={}, cwd=project, text=True, timeout=10)
                    preview = json.loads(result)
                    self.assertTrue(preview["ok"], preview)
                    self.assertEqual(preview["payload"]["model"], model)
                    self.assertEqual(preview["url"], "https://api.icodeeasy.ai/v1/images/generations?async=1")
            self.assertEqual(list(Path(project).iterdir()), [])

    def test_nano_banana_resolution_controls_ratio_and_transparency(self):
        for tier, ratio in (("1k", "1:1"), ("2k", "16:9"), ("4k", "9:16"), ("8k", "1:1")):
            with self.subTest(tier=tier):
                extra = ["--transparent"] if ratio == "1:1" else []
                code, result = self.invoke("gemini-nano-banana-3", "--resolution", tier, *extra)
                self.assertEqual(code, 0, result)
                payload = result["payload"]
                self.assertEqual(payload["image_size"], tier.upper())
                self.assertEqual(payload["aspect_ratio"], ratio)
                self.assertEqual(payload["output_format"], "png" if extra else "jpeg")
                if extra:
                    self.assertEqual(payload["background"], "transparent")

    def test_nano_banana_ext_square_jpeg_and_single_reference(self):
        model = "gemini-nano-banana-3-ext"
        for tier in ("1k", "2k", "4k", "8k"):
            with self.subTest(tier=tier):
                code, result = self.invoke(model, "--resolution", tier, "--async")
                self.assertEqual(code, 0, result)
                self.assertTrue(result["url"].endswith("/v1/images/generations?async=1"))
                self.assertEqual(result["payload"], {
                    "model": model, "prompt": "A lighthouse", "n": 1,
                    "image_size": tier.upper(), "aspect_ratio": "1:1",
                    "response_format": "url", "output_format": "jpeg",
                })
        code, result = self.invoke(model, "--image-url", REF)
        self.assertEqual(code, 0, result)
        self.assertEqual(result["payload"]["image_size"], "1K")
        self.assertEqual(result["payload"]["image_urls"], [REF])
        self.assertNotIn("image_input", result["payload"])
        for args in (("--image-url", REF, "--image-url", REF),
                     ("--image-url", REF, "--resolution", "2k"),
                     ("--transparent",), ("--resolution", "3k"),
                     ("--resolution", "2k", "--aspect-ratio", "16:9"),
                     ("--resolution", "4k", "--aspect-ratio", "9:16"), ("--n", "2")):
            with self.subTest(args=args):
                code, result = self.invoke(model, *args, dry=False)
                self.assertEqual(code, 1, result)
                self.assertFalse(result["ok"])

    def test_reference_limits_and_endpoint(self):
        limits = {
            "muse-image": 9, "hy-image-v3.5-preview": 5,
            "qwen-image-3.0": 3, "qwen-image-3.0-pro": 3, "grok-imagine-image-2.0": 3,
            "gemini-3-pro-image-preview": 4, "gemini-2.5-flash-image": 4,
            "gemini-3.1-flash-image-preview": 4, "gemini-nano-banana-3": 1,
            "gemini-nano-banana-2.1": 8, "minimax-h3-image": 16,
            "minimax-h3-image-highspeed": 16,
        }
        for model, count in limits.items():
            with self.subTest(model=model):
                edit = model.startswith("gemini-") and model != "gemini-nano-banana-2.1"
                command = "edit" if edit else "generate"
                refs = ["--image-url", REF] * count
                code, result = self.invoke(model, *refs, command=command)
                self.assertEqual(code, 0, result)
                self.assertIn("/edits?" if edit else "/generations?", result["url"])
                self.assertEqual(result["payload"]["image_input"], [REF] * count)
                code, result = self.invoke(model, *refs, "--image-file", "not-read.png", dry=False)
                self.assertEqual(code, 1, result)
                self.assertIn(f"at most {count}", result["summary"])

    def test_exact_dimensions_and_model_specific_options(self):
        for model, size in (("minimax-h3-image", "1600x900"), ("hy-image-v3.5-preview", "8192x256"),
                            ("qwen-image-3.0-pro", "2048x2048")):
            with self.subTest(model=model):
                code, preview = self.invoke(model, "--size", size)
                self.assertEqual(code, 0, preview)
                self.assertEqual(preview["payload"], {"model": model, "prompt": "A lighthouse", "n": 1,
                                                       "size": size})
        self.assertEqual(self.invoke("hy-image-v3.5-preview", "--seed", "0")[1]["payload"]["seed"], 0)
        self.assertEqual(self.invoke("minimax-h3-image", "--aspect-ratio", "3:1")[1]["payload"]["image_size"], "2K")
        self.assertNotIn("image_size", self.invoke("muse-image")[1]["payload"])

    def test_incompatible_options_fail_before_credentials(self):
        for model, args in (
            ("midjourney", ["--image-url", REF]), ("midjourney", ["--resolution", "1k"]),
            ("grok-imagine-2.0-fast", ["--image-url", REF]), ("grok-imagine-2.0-fast", ["--quality", "low"]),
            ("grok-imagine-image-2.0", ["--quality", "medium", "--image-url", REF]),
            ("gemini-3.1-flash-lite-image", ["--resolution", "2k"]),
            ("gemini-2.5-flash-image", ["--resolution", "2k"]),
            ("qwen-image-3.0", ["--size", "2049x512"]), ("qwen-image-3.0", ["--resolution", "4k"]),
            ("hy-image-v3.5-preview", ["--size", "4096x4096"]), ("hy-image-v3.5-preview", ["--seed", "-1"]),
            ("minimax-h3-image", ["--size", "1200x900", "--resolution", "2k"]),
            ("minimax-h3-image", ["--aspect-ratio", "1:4"]), ("minimax-h3-image", ["--size", "256x256"]),
            ("minimax-h3-image-highspeed", ["--image-url", "data:image/gif;base64,YQ=="]),
            ("muse-image", ["--resolution", "2k"]), ("muse-image", ["--aspect-ratio", "21:9"]),
            ("gpt-image-2", ["--transparent"]), ("seedream-5-5", ["--midjourney-output", "separate"]),
            ("flux-3-image-klein", ["--output-format", "webp"]),
        ):
            with self.subTest(model=model, args=args):
                code, result = self.invoke(model, *args, dry=False)
                self.assertEqual(code, 1, result)
                self.assertFalse(result["ok"])

    def test_midjourney_separate_downloads_all_four_images_from_one_task(self):
        def completed(base):
            urls = [f"{base}/{index}.png" for index in range(4)]
            return {"status": "completed", "result_url": urls[0], "result_urls": urls}

        responses = [(202, {"task_id": "mj-task"}), (200, completed)] + [(200, b"image")] * 4
        with FakeAPI(responses) as api, tempfile.TemporaryDirectory() as project:
            output = io.StringIO()
            with patch.object(image, "resolve_api_key", return_value=("local", "test")), contextlib.redirect_stdout(output):
                code = image.main(["generate", "--model", "midjourney", "--prompt", "A lighthouse",
                                   "--midjourney-output", "separate", "--json", "--async", "--wait",
                                   "--base-url", api.base_url, "--download-dir", project])
            self.assertEqual(code, 0, output.getvalue())
            self.assertEqual(api.requests[0][2]["midjourney_output"], "separate")
            self.assertEqual([request[0] for request in api.requests], ["POST"] + ["GET"] * 5)
            self.assertEqual(len(json.loads(output.getvalue())["downloads"]), 4)
            self.assertEqual(len(list(Path(project).iterdir())), 4)
