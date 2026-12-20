"""Run the published Grok and Kling examples offline, including the motion presets."""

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


class DedicatedVideoExamples(unittest.TestCase):
    def test_documented_cli_selects_model_and_inputs(self):
        for model, roles in (
            ("grok-imagine-1.5-video", [None]),
            ("kling-v2-6", ["first_frame", "last_frame"]),
            ("kling-3.0-turbo", ["first_frame"]),
            ("kling-v3", []),
            ("kling-v3-omni", [None, None]),
            ("kling-video-o1", ["first_frame", "last_frame"]),
            ("kling-v2-6-motion-control", ["reference_image", "reference_video"]),
            ("kling-v3-motion-control", ["reference_image", "reference_video"]),
        ):
            with self.subTest(model=model), tempfile.TemporaryDirectory() as directory:
                skill = ROOT / (model.replace(".", "-") + "-icodeeasy") / "SKILL.md"
                command, = re.findall(r"```bash\n(.+?)\n```", skill.read_text(encoding="utf-8"), re.S)
                args = shlex.split(command.replace("\\\n", " "))
                script = ROOT / Path(args[1]).relative_to("/absolute/path/to")
                self.assertEqual(script.parent, ROOT / "icodeeasy-video-generations" / "scripts")
                self.assertIn("--dry-run", args)
                self.assertNotIn("--confirm-paid", args)
                output = subprocess.check_output(
                    [sys.executable, str(script), *args[2:]], cwd=directory,
                    env={"PATH": os.defpath}, text=True, timeout=15,
                )
                self.assertEqual(list(Path(directory).iterdir()), [])
                payload = json.loads(output)
                self.assertEqual(payload["model"], model)
                self.assertEqual([item.get("role") for item in payload.get("content", [])], roles)
                if model.endswith("-motion-control"):
                    self.assertEqual(payload["motion_mode"], args[args.index("--mode") + 1])
                    self.assertEqual(payload["character_orientation"], args[args.index("--orientation") + 1])
