"""Exercise Vidu's distinct text, reference and frame modes without network access."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "icodeeasy-video-generations" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from _video_common import UserError, build_standard_parser, build_standard_payload
from viduq3 import MODEL_SPEC as Q3
from viduq3_mix import MODEL_SPEC as MIX
from viduq3_pro import MODEL_SPEC as PRO
from viduq3_turbo import MODEL_SPEC as TURBO
from viduq4_preview import MODEL_SPEC as Q4

FIRST = "vasset_" + "1" * 32
LAST = "vasset_" + "2" * 32
REF = ("--reference-image", FIRST)
PROMPT = ("--prompt", "A leaf drifts across the water")


def payload(spec, *options):
    args = build_standard_parser(spec).parse_args(["run", "--dry-run", *options])
    return build_standard_payload(spec, args)


class ViduTests(unittest.TestCase):
    def reject(self, spec, *options):
        with self.assertRaises((UserError, SystemExit)), contextlib.redirect_stderr(io.StringIO()):
            payload(spec, *options)

    def test_reference_only(self):
        for spec in (Q3, MIX):
            with self.subTest(spec.canonical_id):
                result = payload(spec, *PROMPT, *REF)
                self.assertEqual(result["content"], [
                    {"type": "image_url", "asset_id": FIRST, "role": "reference_image"},
                ])
                self.assertEqual(result["ratio"], "16:9")
                self.assertNotIn("generate_audio", result)
                self.reject(spec, *PROMPT)
                self.reject(spec, *REF)
                self.reject(spec, *PROMPT, *REF, "--no-generate-audio")
                self.reject(spec, *PROMPT, "--reference-image", "https://example.com/p.png")
                self.reject(spec, *PROMPT, "--first-frame", FIRST)
        self.reject(MIX, *PROMPT, *REF, "--resolution", "540p")
        self.assertEqual(payload(Q3, *PROMPT, *REF, "--resolution", "540p")["resolution"], "540p")

    def test_text_or_frames(self):
        for spec in (PRO, TURBO):
            with self.subTest(spec.canonical_id):
                result = payload(spec, *PROMPT)
                self.assertNotIn("content", result)
                self.assertTrue(result["generate_audio"])
                self.reject(spec)
                self.reject(spec, *PROMPT, *REF)
                self.reject(spec, *PROMPT, "--last-frame", LAST)
                framed = payload(spec, "--first-frame", FIRST, "--last-frame", LAST)
                self.assertNotIn("ratio", framed)
                self.assertNotIn("prompt", framed)
                self.assertEqual(framed["content"], [
                    {"type": "image_url", "asset_id": FIRST, "role": "first_frame"},
                    {"type": "image_url", "asset_id": LAST, "role": "last_frame"},
                ])
                self.reject(spec, "--first-frame", FIRST, "--ratio", "16:9")

    def test_q4_first_frame_and_reference_are_distinct(self):
        self.reject(Q4, *PROMPT)
        self.reject(Q4, *REF)
        self.reject(Q4, "--first-frame", FIRST, *PROMPT, *REF)
        self.reject(Q4, "--first-frame", FIRST, "--last-frame", LAST)
        frame = payload(Q4, "--first-frame", FIRST, "--no-generate-audio", "--resolution", "4K")
        self.assertNotIn("ratio", frame)
        self.assertNotIn("prompt", frame)
        self.assertFalse(frame["generate_audio"])
        self.assertEqual(frame["content"][0]["role"], "first_frame")
        ref = payload(Q4, *PROMPT, *REF, "--ratio", "3:4")
        self.assertEqual(ref["content"][0]["role"], "reference_image")
        self.assertEqual(ref["ratio"], "3:4")
        self.assertTrue(ref["generate_audio"])

    def test_limits(self):
        for spec, minimum, images, limit in (
            (Q3, 3, 7, 5000), (MIX, 1, 7, 5000), (Q4, 3, 15, 20000),
            (PRO, 1, 0, 2000), (TURBO, 1, 0, 2000),
        ):
            with self.subTest(spec.canonical_id):
                refs = REF * images
                result = payload(spec, "--prompt", "木" * limit, *refs, "--duration", str(minimum))
                self.assertEqual(result["duration"], minimum)
                self.assertEqual(len(result.get("content", [])), images)
                self.reject(spec, "--prompt", "木" * (limit + 1), *refs)
                self.reject(spec, *PROMPT, *refs, *REF)
                self.reject(spec, *PROMPT, *refs, "--duration", str(minimum - 1))
                self.reject(spec, *PROMPT, *refs, "--duration", "17")

    def test_skill_examples_are_runnable_offline(self):
        for spec in (Q3, PRO, TURBO, MIX, Q4):
            with self.subTest(spec.canonical_id), tempfile.TemporaryDirectory() as tmp:
                doc = ROOT / (spec.canonical_id + "-icodeeasy") / "SKILL.md"
                command = re.search(r"```bash\n(.*?)\n```", doc.read_text(encoding="utf-8"), re.S)[1]
                args = shlex.split(command.replace("\\\n", " "))
                self.assertIn("--dry-run", args)
                self.assertNotIn("--confirm-paid", args)
                script = Path(args[1].replace("/absolute/path/to", str(ROOT)))
                self.assertEqual(script.parent, SCRIPTS)
                result = subprocess.check_output(
                    [sys.executable, str(script), *args[2:]], cwd=tmp, env={"PATH": os.defpath},
                    text=True, timeout=10,
                )
                self.assertEqual(json.loads(result)["model"], spec.canonical_id)
                self.assertFalse(list(Path(tmp).iterdir()))
