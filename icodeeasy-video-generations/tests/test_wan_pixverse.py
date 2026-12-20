"""Offline public request contracts for Wan 3.0, HappyWan and PixVerse V7."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import happywan
import happywan_prime
import pixverse_v7
import wan3_0_video
from _video_common import UserError, build_standard_parser, build_standard_payload


ASSET = "vasset_" + "a" * 32
SECOND = "vasset_" + "b" * 32
IMAGE = "https://cdn.example.com/frame.jpg"


def build(module, *flags: str) -> dict:
    spec = module.MODEL_SPEC
    args = build_standard_parser(spec).parse_args(["create", *flags])
    return build_standard_payload(spec, args)


class WanPixVerseTests(unittest.TestCase):
    def test_text_defaults_through_cli(self) -> None:
        for script, model, resolution, ratio, duration, audio in [
            ("wan3_0_video.py", "wan3.0-video", "480p", "16:9", 2, None),
            ("happywan.py", "happywan", "1080p", "adaptive", 5, True),
            ("happywan_prime.py", "happywan-prime", "1080p", "adaptive", 5, True),
            ("pixverse_v7.py", "pixverse-v7", "720p", "16:9", 5, False),
        ]:
            with self.subTest(model=model):
                result = subprocess.check_output(
                    [sys.executable, str(SCRIPTS / script), "--json", "run",
                     "--dry-run", "--prompt", "Drifting mist"],
                    text=True, timeout=10, env={"PATH": os.defpath},
                )
                expected = {
                    "model": model, "prompt": "Drifting mist", "resolution": resolution,
                    "ratio": ratio, "duration": duration,
                }
                if audio is not None:
                    expected["generate_audio"] = audio
                self.assertEqual(json.loads(result), expected)

    def test_wan_public_first_frame_and_square_output(self) -> None:
        for option in ("--first-frame", "--reference-image"):
            with self.subTest(option=option):
                payload = build(wan3_0_video, "--prompt", "Pan right", "--ratio", "1:1",
                                option, IMAGE, "--duration", "30")
                self.assertEqual(payload["content"], [
                    {"type": "image_url", "role": "first_frame", "image_url": IMAGE}
                ])
                self.assertEqual(payload["ratio"], "1:1")

    def test_happywan_accepts_solo_last_frame_and_prime_hdr(self) -> None:
        payload = build(happywan, "--last-frame", ASSET)
        self.assertNotIn("prompt", payload)
        self.assertEqual(payload["content"], [
            {"type": "image_url", "role": "last_frame", "asset_id": ASSET}
        ])
        prime = build(happywan_prime, "--first-frame", ASSET, "--last-frame", SECOND,
                      "--resolution", "4k-hdr", "--duration", "45", "--no-generate-audio")
        self.assertEqual(prime["resolution"], "4k-hdr")
        self.assertNotIn("dynamic_range", prime)
        self.assertFalse(prime["generate_audio"])
        self.assertEqual([image["role"] for image in prime["content"]],
                         ["first_frame", "last_frame"])

    def test_pixverse_uses_mode_specific_ratio(self) -> None:
        frame = build(pixverse_v7, "--first-frame", ASSET)
        self.assertNotIn("ratio", frame)
        self.assertNotIn("prompt", frame)
        refs = build(pixverse_v7, "--reference-image", ASSET, "--prompt", "A lake",
                     "--duration", "60", "--resolution", "2k", "--generate-audio")
        self.assertEqual(refs["ratio"], "auto")
        self.assertTrue(refs["generate_audio"])
        self.assertEqual(refs["content"], [
            {"type": "image_url", "role": "reference_image", "asset_id": ASSET}
        ])
        self.assertEqual(build(pixverse_v7, "--reference-image", ASSET, "--prompt",
                               "Rain", "--ratio", "3:2")["ratio"], "3:2")

    def test_reference_image_limits(self) -> None:
        for module, limit in ((happywan, 50), (happywan_prime, 50), (pixverse_v7, 30)):
            with self.subTest(model=module.MODEL_SPEC.canonical_id):
                flags = ["--reference-image", ASSET] * limit
                if module is pixverse_v7:
                    flags.extend(["--prompt", "Mountain"])
                self.assertEqual(len(build(module, *flags)["content"]), limit)
                with self.assertRaises(UserError):
                    build(module, *flags, "--reference-image", SECOND)

    def test_invalid_shapes_are_rejected_before_submission(self) -> None:
        for module, flags in [
            (wan3_0_video, ["--prompt", "A", "--ratio", "1:1", "--resolution", "720p"]),
            (wan3_0_video, ["--prompt", "A", "--first-frame", IMAGE, "--reference-image", IMAGE]),
            (wan3_0_video, ["--prompt", "A", "--generate-audio"]),
            (wan3_0_video, ["--first-frame", IMAGE]),
            (happywan, []),
            (happywan, ["--prompt", "A", "--resolution", "4k"]),
            (happywan, ["--last-frame", ASSET, "--reference-image", SECOND]),
            (happywan_prime, ["--prompt", "水" * 20001]),
            (happywan_prime, ["--first-frame", IMAGE]),
            (pixverse_v7, ["--prompt", "A", "--ratio", "auto"]),
            (pixverse_v7, ["--first-frame", ASSET, "--ratio", "1:1"]),
            (pixverse_v7, ["--first-frame", ASSET, "--reference-image", SECOND]),
            (pixverse_v7, ["--reference-image", ASSET]),
            (pixverse_v7, ["--last-frame", ASSET]),
            (pixverse_v7, ["--prompt", "A", "--duration", "61"]),
        ]:
            with self.subTest(model=module.MODEL_SPEC.canonical_id, option=flags[:1]):
                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises((SystemExit, UserError)):
                    build(module, *flags)


if __name__ == "__main__":
    unittest.main()
