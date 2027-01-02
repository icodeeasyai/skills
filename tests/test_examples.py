"""Smoke tests for the sample project. No credentials or generated media needed."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


class OfflineExamples(unittest.TestCase):
    def preview(self, *args, success=True, script="preview.py"):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, str(EXAMPLES / script), *args],
                cwd=directory, env={"PATH": os.defpath}, text=True, capture_output=True,
                timeout=30,
            )
            self.assertEqual(list(Path(directory).iterdir()), [])
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)
        return result.stderr

    def test_rainy_window(self):
        scene = self.preview()
        self.assertEqual(set(scene), {"image", "video", "audio", "mesh"})
        image, video, audio, mesh = [scene[k] for k in ("image", "video", "audio", "mesh")]
        self.assertEqual(image["model"], "gpt-image-2.6-sunburst")
        self.assertEqual((image["image_size"], image["output_format"]), ("1K", "png"))
        self.assertEqual((image["aspect_ratio"], video["ratio"]), ("16:9", "16:9"))
        self.assertEqual(video["model"], "doubao-seedance-2-5-flash")
        self.assertEqual(video["resolution"], "480p")
        self.assertTrue(video["generate_audio"])
        self.assertEqual((video["duration"], audio["duration_seconds"]), (6, 6))
        self.assertEqual(audio["model"], "elevenlabs-sfx-v3")
        self.assertTrue(audio["loop"])
        self.assertEqual(mesh, {
            "model": "hy-3d-3.6", "texture": False,
            "prompt": "a blue ceramic cup with a round handle",
        })
        for task in (image, video):
            self.assertIn(mesh["prompt"], task["prompt"])

    def test_geometry_uses_only_one_reference_image(self):
        self.assertEqual(self.preview("geometry"), {"geometry": {
            "model": "hy-3d-3.6", "texture": False,
            "options": {"generate_type": "Geometry", "face_count": 100000},
            "image_url": "https://example.com/cup.png",
        }})

    def test_flash_changes_only_the_3d_model(self):
        for task in ("mesh", "geometry"):
            with self.subTest(task=task):
                expected = self.preview(task)
                self.assertEqual(expected[task]["model"], "hy-3d-3.6")
                expected[task]["model"] = "hy-3d-3.6-flash"
                self.assertEqual(self.preview(task, "--flash"), expected)
        self.assertIn("--flash", self.preview("image", "--flash", success=False))

    def test_geometry_tutorial_links(self):
        for filename, prefix in (("README.md", ""), ("README.en.md", "/en")):
            main = (ROOT / filename).read_text(encoding="utf-8")
            tutorial = (EXAMPLES / filename).read_text(encoding="utf-8")
            self.assertIn(f"](examples/{filename}#geometry)", main)
            self.assertIn("python3 examples/preview.py geometry --flash", tutorial)
            self.assertIn("## Geometry", tutorial)
            for suffix in ("", "-flash"):
                self.assertIn(f"](../hunyuan-3d-3-6{suffix}-icodeeasy/SKILL.md)", tutorial)
                self.assertIn(f"](https://icodeeasy.ai{prefix}/docs/hy-3d-3-6{suffix}/"
                              "?utm_source=icodeeasy_skills&utm_medium=owned)", tutorial)

    def test_tripo_h35_examples_use_shared_runner(self):
        skill = ROOT / "tripo-h3-5-icodeeasy" / "SKILL.md"
        runner = ROOT / "icodeeasy-3d-generations" / "scripts" / "model3d_task.py"
        requests = [json.loads(sample) for sample in re.findall(
            r"```json\n(.*?)\n```", skill.read_text(encoding="utf-8"), re.DOTALL
        )]
        self.assertEqual(len(requests), 2)
        for payload, field in zip(requests, ("prompt", "image_views")):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                self.assertEqual(payload["model"], "tripo-h3.5")
                self.assertIn(field, payload)
                if field == "image_views":
                    self.assertEqual(set(payload[field]), {"front", "left"})
                result = subprocess.check_output(
                    [sys.executable, str(runner), "run", "--request", "-",
                     "--dry-run", "--output", "preview.glb"],
                    cwd=directory, env={"PATH": os.defpath}, input=json.dumps(payload),
                    text=True, timeout=30,
                )
                preview = json.loads(result)
                self.assertTrue(preview["dry_run"])
                self.assertEqual(preview["url"], "https://api.icodeeasy.ai/v1/3d/generations")
                self.assertEqual(preview["payload"], payload)
                self.assertEqual(list(Path(directory).iterdir()), [])

    def test_controlled_image_pair(self):
        scene = self.preview("compare", "--ratio", "1:1")
        left, right = scene["sunburst"], scene["flare"]
        self.assertEqual(left.pop("model"), "gpt-image-2.6-sunburst")
        self.assertEqual(right.pop("model"), "gpt-image-2.6-flare")
        self.assertEqual(left["aspect_ratio"], "1:1")
        self.assertEqual(left, right)

    def test_speech_comparison(self):
        self.assertEqual(self.preview(script="speech.py"), [
            {"model": model, "input": "The rain has stopped. The road ahead is clear. 雨停了。",
             "voice": "Rachel", "response_format": "mp3"}
            for model in ("eleven-multilingual-v2", "eleven-v3", "eleven-v4")
        ])
        self.assertIn("--confirm-paid", self.preview("--confirm-paid", script="speech.py", success=False))

    def test_reframe_and_retime(self):
        scene = self.preview("--seconds", "8", "--ratio", "9:16")
        self.assertEqual(scene["image"]["aspect_ratio"], "9:16")
        self.assertEqual(scene["video"]["ratio"], "9:16")
        self.assertEqual(scene["video"]["duration"], 8)
        self.assertEqual(scene["audio"]["duration_seconds"], 8)

    def test_preview_only(self):
        self.assertIn("--confirm-paid", self.preview("--confirm-paid", success=False))
        self.assertIn("--seconds", self.preview("--seconds", "31", success=False))
        self.assertEqual(list(self.preview("mesh")), ["mesh"])

    def test_quickstart_and_comparison_links(self):
        for filename, prefix in (("README.md", ""), ("README.en.md", "/en")):
            main = (ROOT / filename).read_text(encoding="utf-8")
            tutorial = (EXAMPLES / filename).read_text(encoding="utf-8")
            self.assertIn(f"](examples/{filename})", main)
            self.assertIn("python3 examples/speech.py", tutorial)
            for body in (main, tutorial):
                self.assertIn("python3 examples/preview.py", body)
                self.assertIn(f"](https://icodeeasy.ai{prefix}/docs/model-comparison/"
                              "?utm_source=icodeeasy_skills&utm_medium=owned)", body)
