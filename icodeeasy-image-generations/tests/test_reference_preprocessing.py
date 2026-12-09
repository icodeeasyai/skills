"""Exercise reference preprocessing through the actual local image CLI."""

from __future__ import annotations

import base64
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib

from test_generate_image import FakeAPI


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
spec = importlib.util.spec_from_file_location("reference_images", SCRIPTS / "_reference_images.py")
assert spec and spec.loader
reference_images = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference_images)
ORIGINALS = (
    "gpt-image-2-original",
    "gpt-image-2.5-flare-original",
    "gpt-image-2.5-sunburst-original",
    "gpt-image-2.6-flare-original",
    "gpt-image-2.6-sunburst-original",
)
FLUX_2 = ("flux-2-pro", "flux-2-max", "flux-2-flex")
LARGE = (2048, 1536)


def make_png(width: int, height: int, *, alpha: bool = False, animated: bool = False) -> bytes:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    pixel = b"\xff\xa2\x04\x77" if alpha else b"\xff\xa2\x04"
    pixels = zlib.compress((b"\x00" + pixel * width) * height)
    file_header = b"\x89PNG\r\n\x1a\n"
    file_header += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6 if alpha else 2, 0, 0, 0))
    frame_header = struct.pack(">IIIIHHBB", width, height, 0, 0, 1, 5, 0, 0)
    if animated:
        file_header += chunk(b"acTL", struct.pack(">II", 2, 0))
        file_header += chunk(b"fcTL", struct.pack(">I", 0) + frame_header)
    file_header += chunk(b"IDAT", pixels)
    if animated:
        file_header += chunk(b"fcTL", struct.pack(">I", 1) + frame_header)
        file_header += chunk(b"fdAT", struct.pack(">I", 2) + pixels)
    return file_header + chunk(b"IEND", b"")


class ReferencePreprocessingTests(unittest.TestCase):
    def invoke(self, api, model, *arguments, gif=False):
        runner = "generate_image26_gif.py" if gif else "generate_image.py"
        command = "generate" if gif or model in FLUX_2 else "edit"
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / runner), command, "--model", model,
             "--prompt", "Reference preprocessing", "--base-url", api.base_url, "--json", *arguments],
            capture_output=True, text=True, check=True, timeout=20,
            env={**os.environ, "OPENAI_API_KEY": "test-local-only", "ANTHROPIC_AUTH_TOKEN": ""},
        )
        self.assertTrue(json.loads(result.stdout)["ok"])
        method, path, payload = api.requests[-1]
        self.assertEqual(method, "POST")
        self.assertTrue(path.startswith(f"/v1/images/{'edits' if command == 'edit' else 'generations'}"))
        self.assertEqual(payload["model"], model)
        if gif:
            self.assertEqual(payload["output_format"], "gif")
        field = "image_input" if model in FLUX_2 else "image_urls"
        references = [
            base64.b64decode(value.split(",", 1)[1]) if value.startswith("data:") else value
            for value in payload[field]
        ]
        return references, result.stderr

    @unittest.skipUnless(importlib.util.find_spec("PIL") or shutil.which("magick"), "Requires an optional resize backend")
    def test_originals_and_single_reference_flux_resize_only_the_upload(self):
        models = [(model, False) for model in (*ORIGINALS, *FLUX_2)]
        models += [(model, True) for model in ORIGINALS[-2:]]
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "reference.png"
            original = make_png(*LARGE)
            path.write_bytes(original)
            responses = [
                (200, {"data": [{"url": "https://example.test/result.gif" if gif else "https://example.test/result.png"}]})
                for _, gif in models
            ]
            with FakeAPI(responses) as api:
                for model, gif in models:
                    with self.subTest(model=model, gif=gif):
                        opt_in = ["--optimize-references"] if model in ORIGINALS else []
                        (uploaded,), stderr = self.invoke(api, model, "--image-file", str(path), *opt_in, gif=gif)
                        width, height = struct.unpack(">II", uploaded[16:24])
                        self.assertLessEqual(width * height, 2 * 1024 * 1024)
                        self.assertAlmostEqual(width / height, LARGE[0] / LARGE[1], places=3)
                        self.assertIn("resized for upload", stderr)
            self.assertEqual(path.read_bytes(), original)

    def test_keep_original_transparency_animation_ext_and_flux_multi_are_untouched(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "reference.png"
            original = make_png(*LARGE)
            path.write_bytes(original)
            transparent = Path(temporary) / "transparent.png"
            transparent.write_bytes(make_png(*LARGE, alpha=True))
            animated = Path(temporary) / "animation.png"
            animated.write_bytes(make_png(*LARGE, animated=True))
            at_limit = Path(temporary) / "at-limit.png"
            at_limit.write_bytes(make_png(2048, 1024))
            url = "https://example.test/reference.png"
            local = ["--image-file", str(path)]
            opt_in = ["--optimize-references"]
            keep_original = ["--keep-original"]
            cases = (
                (ORIGINALS[0], False, local, [original]),
                (ORIGINALS[-1], True, local, [original]),
                (ORIGINALS[0], False, local + opt_in + keep_original, [original]),
                (ORIGINALS[-1], True, local + opt_in + keep_original, [original]),
                (FLUX_2[0], False, local + keep_original, [original]),
                ("gpt-image-2.6-sunburst", False, local + opt_in, [original]),
                ("gpt-image-2.6-sunburst", True, local + opt_in, [original]),
                (FLUX_2[-1], False, local + opt_in + ["--image-url", url], [url, original]),
                (ORIGINALS[0], False, opt_in + ["--image-url", url], [url]),
                (ORIGINALS[0], False, opt_in + ["--image-file", str(transparent)], [transparent.read_bytes()]),
                (ORIGINALS[0], False, opt_in + ["--image-file", str(animated)], [animated.read_bytes()]),
                (ORIGINALS[0], False, opt_in + ["--image-file", str(at_limit)], [at_limit.read_bytes()]),
            )
            responses = [
                (200, {"data": [{"url": "https://example.test/result.gif" if gif else "https://example.test/result.png"}]})
                for _, gif, _, _ in cases
            ]
            with FakeAPI(responses) as api:
                for model, gif, arguments, expected in cases:
                    with self.subTest(model=model, gif=gif, arguments=arguments):
                        references, stderr = self.invoke(api, model, *arguments, gif=gif)
                        self.assertEqual(references, expected)
                        self.assertNotIn("resized for upload", stderr)

    def test_unavailable_decoder_preserves_original_and_reports_why(self):
        source = make_png(*LARGE)
        with patch.object(reference_images, "resize_with_pillow", side_effect=ImportError), (
            patch.object(reference_images.shutil, "which", return_value=None)
        ), contextlib.redirect_stderr(io.StringIO()) as stderr:
            self.assertIs(reference_images.prepare_reference(source, "image/png"), source)
        self.assertIn("kept at original size", stderr.getvalue())

    def test_byte_and_decode_limits(self):
        source = b"test fixture"
        with patch.object(reference_images, "MAX_INPUT_BYTES", len(source) - 1), (
            patch.object(reference_images, "resize_with_pillow")
        ) as decoder, contextlib.redirect_stderr(io.StringIO()):
            self.assertIs(reference_images.prepare_reference(source, "image/png"), source)
        decoder.assert_not_called()
        with self.assertRaises(reference_images.ResizeUnavailable):
            reference_images.target_size(16_384, 16_384)

    def test_resized_bytes_over_inline_limit_fall_back_to_original(self):
        source = b"original"
        with patch.object(reference_images, "MAX_INLINE_BYTES", 9), (
            patch.object(reference_images, "resize_with_pillow", return_value=b"resized fixture")
        ), contextlib.redirect_stderr(io.StringIO()) as stderr:
            self.assertIs(reference_images.prepare_reference(source, "image/png"), source)
        self.assertIn("exceeds the inline reference upload limit", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
