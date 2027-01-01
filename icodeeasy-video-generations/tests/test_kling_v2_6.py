"""Old installations must stop before submission and explain how to recover a task."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from fake_video_api import FakeVideoAPI
from test_model_runner_recovery import SCRIPTS, _run, _run_human
from test_video_task_cli import _base_args, _run as run_existing_task


class RetiredKlingTests(unittest.TestCase):
    def test_old_commands_report_retirement_without_contacting_the_api(self):
        cases = (
            ("kling_v2_6.py", ("--prompt", "Dawn")),
            ("kling_video_o1.py", ("--prompt", "Dawn", "--duration", "5")),
            ("kling_v2_6_motion_control.py", (
                "--reference-image", "https://cdn.example/frame.png",
                "--reference-video", "https://cdn.example/motion.mp4",
            )),
        )
        with FakeVideoAPI() as api:
            for script, inputs in cases:
                with self.subTest(script=script):
                    for command in ("create", "run"):
                        result = _run(SCRIPTS / script, api.base_url, command, "--confirm-paid", *inputs)
                        self.assertEqual(result.returncode, 1)
                        self.assertEqual(result.stderr, "")
                        error = json.loads(result.stdout)["error"]
                        self.assertEqual(error["code"], "model_retired")
                        self.assertIn("video_task.py poll", error["message"])
                        self.assertIn("video_task.py download", error["message"])
                    preview = _run_human(SCRIPTS / script, api.base_url, "run", "--dry-run", *inputs)
                    self.assertEqual(preview.returncode, 1)
                    self.assertIn("retired", preview.stderr)
                    self.assertNotIn("cdn.example", preview.stderr)
            self.assertEqual([r["method"] for r in api.requests], [])

    def test_existing_task_recovery_only_uses_get(self):
        with FakeVideoAPI() as api, tempfile.TemporaryDirectory() as directory:
            args = _base_args(api.base_url)
            output = Path(directory) / "video.mp4"
            poll = run_existing_task(*args, "poll", "vid_existing")
            self.assertEqual(poll.returncode, 0, poll.stderr)
            self.assertEqual(json.loads(poll.stdout)["status"], "succeeded")
            download = run_existing_task(*args, "download", "vid_existing", "--output", str(output))
            self.assertEqual(download.returncode, 0, download.stderr)
            self.assertTrue(output.read_bytes().startswith(b"\x00\x00\x00\x18ftyp"))
            self.assertEqual([(r["method"], r["path"]) for r in api.requests], [
                ("GET", "/v1/videos/tasks/vid_existing"),
                ("GET", "/v1/videos/tasks/vid_existing/content"),
            ])
