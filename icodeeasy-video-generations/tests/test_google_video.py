"""Offline coverage for the Google video CLI examples and input modes."""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shlex
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from _video_common import UserError, build_standard_parser, build_standard_payload
from gemini_omni_1_1_flash import MODEL_SPEC as OMNI11
from gemini_omni_1_2_flash import MODEL_SPEC as OMNI12
from gemini_omni_flash_preview import MODEL_SPEC as PREVIEW
from veo3_1_fast import MODEL_SPEC as VEO


def payload(spec, *options):
    args = build_standard_parser(spec).parse_args(["run", "--prompt", "A quiet lake", *options])
    return build_standard_payload(spec, args)


def references(count):
    return [value for n in range(count) for value in ("--reference-image", f"vasset_image{n}")]


class GoogleVideoTests(unittest.TestCase):
    def reject(self, spec, *options):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises((SystemExit, UserError)):
            payload(spec, *options)

    def test_published_commands_run_offline(self):
        for spec in (OMNI11, OMNI12, PREVIEW, VEO):
            with self.subTest(model=spec.canonical_id):
                skill = spec.canonical_id.replace(".", "-") + "-icodeeasy"
                body = (SCRIPTS.parents[1] / skill / "SKILL.md").read_text(encoding="utf-8")
                command = re.search(r"```bash\n(.*?)\n```", body, re.DOTALL).group(1)
                args = shlex.split(command.replace("\\\n", " "))
                self.assertIn("--dry-run", args)
                self.assertNotIn("--confirm-paid", args)
                result = subprocess.check_output(
                    [sys.executable, str(SCRIPTS / Path(args[1]).name), *args[2:]],
                    env={"PATH": os.defpath}, text=True, timeout=10,
                )
                data = json.loads(result)
                self.assertEqual(data["model"], spec.canonical_id)
                self.assertNotIn("generate_audio", data)
                self.assertNotIn("content", data)

    def test_omni_11_distinguishes_first_frame_and_references(self):
        self.assertEqual(payload(OMNI11)["duration"], 6)
        frame = payload(OMNI11, "--first-frame", "vasset_picture")
        self.assertEqual(frame["content"], [
            {"type": "image_url", "asset_id": "vasset_picture", "role": "first_frame"},
        ])
        for count in (1, 3):
            self.assertEqual([x["role"] for x in payload(OMNI11, *references(count))["content"]],
                             ["reference_image"] * count)
        self.reject(OMNI11, *references(2))
        self.reject(OMNI11, "--last-frame", "vasset_end")
        self.reject(OMNI11, "--reference-video", "vasset_clip")
        self.reject(OMNI11, "--duration", "5")

    def test_omni_12_duration_depends_on_mode(self):
        self.assertEqual(payload(OMNI12)["duration"], 10)
        self.assertEqual(payload(OMNI12, *references(10))["generation_mode"], "reference")
        self.reject(OMNI12, *references(11))
        first = ("--first-frame", "vasset_a")
        pair = (*first, "--last-frame", "vasset_b")
        self.assertEqual(payload(OMNI12, *first, "--duration", "15")["duration"], 15)
        self.assertEqual(payload(OMNI12, *pair, "--duration", "10")["duration"], 10)
        self.reject(OMNI12, *pair, "--duration", "11")
        video = ("--reference-video", "vasset_video")
        edit = payload(OMNI12, *video)
        self.assertEqual(edit["generation_mode"], "edit")
        self.assertNotIn("duration", edit)
        self.assertEqual(edit["content"], [
            {"type": "video_url", "asset_id": "vasset_video", "role": "reference_video"},
        ])
        self.reject(OMNI12, *video, "--duration", "10")
        self.reject(OMNI12, *video, "--generation-mode", "extend", "--duration", "11")
        self.reject(OMNI12, "--source-task-id", "vid_1785398400000000000", "--duration", "15")
        extend = payload(OMNI12, *video, "--generation-mode", "extend", "--duration", "3")
        self.assertEqual((extend["generation_mode"], extend["duration"]), ("extend", 3))

    def test_preview_leaves_timing_to_the_prompt(self):
        self.assertNotIn("duration", payload(PREVIEW))
        self.assertEqual(len(payload(PREVIEW, *references(16))["content"]), 16)
        self.reject(PREVIEW, *references(17))
        self.reject(PREVIEW, "--duration", "6")
        self.reject(PREVIEW, "--first-frame", "vasset_first")
        video = ("--reference-video", "vasset_video")
        edit = payload(PREVIEW, *video)
        self.assertNotIn("ratio", edit)
        self.assertNotIn("duration", edit)
        self.reject(PREVIEW, *video, "--ratio", "16:9")

    def test_omni_extension_is_separate_from_video_input(self):
        for spec in (PREVIEW, OMNI12):
            source = ("--source-task-id", "vid_1785398400000000000")
            extend = payload(spec, *source)
            self.assertEqual(extend["source_task_id"], "vid_1785398400000000000")
            self.assertEqual(extend["generation_mode"], "extend")
            self.assertNotIn("content", extend)
            self.reject(spec, *source, "--generation-mode", "edit")
            self.reject(spec, *source, "--reference-video", "vasset_clip")
            self.reject(spec, *source, *references(1))
            self.reject(spec, "--source-task-id", "invalid id")
            self.reject(spec, "--generation-mode", "extend")

    def test_veo_has_fixed_timing_and_implicit_modes(self):
        for options in ([], references(3), ["--first-frame", "vasset_a", "--last-frame", "vasset_b"]):
            data = payload(VEO, *options)
            self.assertEqual(data["duration"], 8)
            self.assertNotIn("generation_mode", data)
        self.reject(VEO, *references(4))
        self.reject(VEO, "--duration", "6")
        self.reject(VEO, "--last-frame", "vasset_end")

    def test_frames_and_references_are_distinct_and_assets_are_required(self):
        for spec in (VEO, OMNI11, OMNI12):
            self.reject(spec, "--first-frame", "vasset_start", *references(1))
        for spec in (VEO, OMNI11, OMNI12, PREVIEW):
            self.reject(spec, "--reference-image", "https://example.com/photo.png")
            self.reject(spec, "--no-generate-audio")
