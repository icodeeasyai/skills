"""Exercise preview payloads against the public video generation contract."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class VideoPayloadTests(unittest.TestCase):
    def preview(self, script, *flags, reject=False):
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / (script + ".py")), "--json", "run", "--dry-run", *flags],
            text=True, capture_output=True, env={"PATH": os.defpath}, timeout=5,
        )
        if reject:
            self.assertNotEqual(proc.returncode, 0)
            self.assertNotIn("Traceback", proc.stderr)
            return
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_kling_text_and_frame_modes(self):
        for script, model in (("kling_v4", "kling-v4"), ("kling_v4_flash", "kling-v4-flash"),
                              ("kling_v4_5_preview", "kling-v4.5-preview")):
            with self.subTest(script=script):
                payload = self.preview(script, "--prompt", "Dawn")
                self.assertEqual(payload["model"], model)
                self.assertEqual(payload["ratio"], "16:9")
                self.assertEqual(payload["duration"], 5)
                self.assertEqual(payload["resolution"], "1080p" if script == "kling_v4_5_preview" else "720p")
                self.preview(script, "--prompt", "Dawn", "--no-generate-audio", reject=True)
                self.preview(script, "--prompt", "Dawn", "--first-frame", "https://example.com/1.jpg", reject=True)
                self.preview(script, "--prompt", "Dawn", "--last-frame", "vasset_one", reject=True)
        for script in ("kling_v4", "kling_v4_flash"):
            frame = self.preview(script, "--first-frame", "vasset_first")
            self.assertNotIn("ratio", frame)
            self.assertNotIn("prompt", frame)
            self.assertEqual(frame["content"], [
                {"type": "image_url", "asset_id": "vasset_first", "role": "first_frame"}
            ])
        for script in ("kling_v4_flash", "kling_v4_5_preview"):
            self.preview(script, "--prompt", "Dawn", "--first-frame", "vasset_first",
                         "--ratio", "16:9", reject=True)

    def test_kling_reference_edit_and_extension(self):
        source = ("--prompt", "Dawn", "--reference-video", "vasset_source")
        for script in ("kling_v4", "kling_v4_flash"):
            ref = self.preview(script, *source, "--reference-image", "vasset_one", "--ratio", "auto")
            self.assertEqual(ref["omni_reference_task_type"], "reference")
            self.assertEqual(ref["content"], [
                {"type": "image_url", "asset_id": "vasset_one", "role": "reference_image"},
                {"type": "video_url", "asset_id": "vasset_source", "role": "reference_video"},
            ])
            edit = self.preview(script, *source, "--mode", "edit")
            self.assertNotIn("duration", edit)
            self.assertNotIn("ratio", edit)
            self.assertEqual(edit["omni_reference_task_type"], "edit")
            self.assertEqual(self.preview(script, *source, "--mode", "edit", "--duration", "8")["duration"], 8)
            self.preview(script, *source, "--mode", "edit", "--reference-video", "vasset_two", reject=True)
            self.preview(script, *source, "--mode", "extend", "--ratio", "1:1", reject=True)
            self.preview(script, *source, "--first-frame", "vasset_first", reject=True)
            self.preview(script, "--prompt", "Dawn", "--mode", "reference", reject=True)
        extension = self.preview("kling_v4", *source, "--mode", "extend", "--last-frame", "vasset_last")
        self.assertNotIn("ratio", extension)
        self.assertEqual(extension["content"][0]["role"], "last_frame")
        self.preview("kling_v4_flash", *source, "--mode", "extend", "--last-frame", "vasset_last", reject=True)
        self.preview("kling_v4_flash", *source, "--duration", "21", reject=True)

    def test_kling_preview_limits(self):
        self.preview("kling_v4_5_preview", "--first-frame", "vasset_first", reject=True)
        self.preview("kling_v4_5_preview", "--prompt", "Dawn", "--resolution", "720p", reject=True)
        self.preview("kling_v4_5_preview", "--prompt", "Dawn", "--reference-image", "vasset_image", reject=True)
        frames = self.preview("kling_v4_5_preview", "--prompt", "Dawn", "--first-frame", "vasset_first",
                              "--last-frame", "vasset_last", "--resolution", "480p", "--duration", "45")
        self.assertNotIn("ratio", frames)
        self.assertEqual([m["role"] for m in frames["content"]], ["first_frame", "last_frame"])

    def test_flux_keyframe_order_draft_and_source(self):
        frames = ("--first-frame", "vasset_first", "--last-frame", "vasset_last")
        middle = ("--reference-image", "vasset_middle")
        draft = self.preview("flux_3_video", "--prompt", "Dawn", *frames, *middle, *middle, "--draft",
                             "--reference-video", "vasset_clip", "--no-generate-audio")
        self.assertTrue(draft["draft"])
        self.assertFalse(draft["generate_audio"])
        self.assertEqual([m["asset_id"] for m in draft["content"]],
                         ["vasset_first", "vasset_middle", "vasset_middle", "vasset_last", "vasset_clip"])
        self.preview("flux_3_video", "--prompt", "Dawn", *frames, *(middle * 9), reject=True)
        self.preview("flux_3_video", "--prompt", "Dawn", "--draft", "--resolution", "fhd", reject=True)
        source = ("--source-task-id", "v1_owned", "--resolution", "fhd")
        enhance = self.preview("flux_3_video", *source)
        self.assertEqual(enhance, {"model": "flux-3-video", "generation_mode": "draft_enhance",
                                   "source_task_id": "v1_owned", "resolution": "fhd"})
        for flags in (("--duration", "5"), ("--generate-audio",), ("--prompt", "Dawn"), frames):
            self.preview("flux_3_video", *source, *flags, reject=True)

    def test_seedance_reference_images_and_frame_guidance_are_distinct(self):
        one = "https://example.com/one.jpg"
        clip = "https://example.com/clip.mp4"
        args = ("doubao_seedance_2_6", "--prompt", "Dawn")
        plain = self.preview(*args)
        self.assertEqual(plain, {"model": "doubao-seedance-2-6", "prompt": "Dawn", "generate_audio": True,
                                 "resolution": "720p", "duration": 4, "ratio": "9:16"})
        image = self.preview(*args, "--reference-image", one, "--ratio", "1:1")
        self.assertEqual(image["ratio"], "1:1")
        self.assertEqual(image["content"][0]["role"], "reference_image")
        frame = self.preview(*args, "--first-frame", one, "--resolution", "4K", "--duration", "30")
        self.assertEqual(frame["ratio"], "adaptive")
        ref = self.preview(*args, "--reference-image", one, "--reference-video", clip, "--no-generate-audio")
        self.assertFalse(ref["generate_audio"])
        self.assertEqual(ref["content"][1], {"role": "reference_video", "type": "video_url", "video_url": clip})
        for flags in (("--ratio", "16:9"), ("--reference-image", one), ("--reference-video", clip)):
            self.preview(*args, "--first-frame", one, *flags, reject=True)
        self.preview(*args, "--last-frame", one, reject=True)
        self.preview(*args, "--resolution", "480p", reject=True)

    def test_seedance26_flash_defaults_and_bounds(self):
        script = "doubao_seedance_2_6_flash"
        args = (script, "--prompt", "Sunrise")
        self.assertEqual(self.preview(*args), {
            "model": "doubao-seedance-2-6-flash", "prompt": "Sunrise", "generate_audio": True,
            "resolution": "720p", "duration": 4, "ratio": "9:16",
        })
        self.preview(script, reject=True)
        for flags in (("--duration", "3"), ("--duration", "31"), ("--resolution", "4K")):
            self.preview(*args, *flags, reject=True)

    def test_seedance26_flash_frames_and_references(self):
        args = ("doubao_seedance_2_6_flash", "--prompt", "Sunrise")
        image = "https://example.com/first.jpg"
        last = "https://example.com/last.jpg"
        clip = ("--reference-video", "https://example.com/clip.mp4")
        ref = ("--reference-image", image)
        frames = self.preview(*args, "--first-frame", image, "--last-frame", last,
                              "--resolution", "480p", "--duration", "30")
        self.assertEqual(frames["ratio"], "adaptive")
        self.assertEqual([item["role"] for item in frames["content"]], ["first_frame", "last_frame"])
        self.assertEqual(self.preview(*args, *ref, "--ratio", "1:1")["ratio"], "1:1")
        refs = self.preview(*args, *ref, "--reference-image", last, *(clip * 5),
                            "--resolution", "1080p", "--no-generate-audio")
        self.assertFalse(refs["generate_audio"])
        self.assertEqual([item["role"] for item in refs["content"]],
                         ["reference_image"] * 2 + ["reference_video"] * 5)
        for flags in (ref * 3, clip * 6, ("--last-frame", last)):
            self.preview(*args, *flags, reject=True)
        for flags in (ref, clip, ("--ratio", "16:9")):
            self.preview(*args, "--first-frame", image, *flags, reject=True)


if __name__ == "__main__":
    unittest.main()
