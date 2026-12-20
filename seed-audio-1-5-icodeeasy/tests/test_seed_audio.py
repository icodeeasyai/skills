"""No network, credentials or paid tasks are required."""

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
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import seed_audio as audio

TASK = "mus_example"
ACCEPTED = {"code": 202, "data": [{"task_id": TASK, "status": "submitted"}]}
SIGNED = "https://media.example/audio.mp3?signature=private"


def task(status="completed", **fields):
    return {"code": 200, "data": {
        "model": audio.MODEL, "id": TASK, "status": status,
        "result": {"music": [{"audio_url": SIGNED}]}, **fields,
    }}


class SeedAudioTests(unittest.TestCase):
    def invoke(self, args, responses=()):
        out, err = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, {"ICODEEASY_API_KEY": "local-fixture"}), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                patch.object(audio, "fetch", side_effect=responses) as fetch:
            code = audio.main(args)
        self.assertNotIn("local-fixture", out.getvalue() + err.getvalue())
        self.assertNotIn("signature=private", out.getvalue() + err.getvalue())
        return code, out.getvalue(), err.getvalue(), [call.args[0] for call in fetch.call_args_list]

    def test_documented_preview_works_without_key(self):
        block = re.search(r"```bash\n(.+?)\n```", (SKILL / "SKILL.md").read_text(), re.S)[1]
        command = shlex.split(block.replace("\\\n", " "))
        with tempfile.TemporaryDirectory() as directory:
            output = subprocess.check_output(
                [sys.executable, str(SKILL / "scripts" / "seed_audio.py"), *command[2:]],
                cwd=directory, env={"PATH": os.defpath}, text=True, timeout=10)
            self.assertEqual(list(Path(directory).iterdir()), [])
        preview = json.loads(output)
        self.assertEqual(preview["url"], "https://api.icodeeasy.ai/v1/music/generations")
        self.assertEqual(preview["payload"]["model"], "seed-audio-1.5")
        self.assertEqual(preview["payload"]["audio_config"], {"speech_rate": -5})
        self.assertIn("[0.5s:4s]", preview["payload"]["prompt"])

    def test_validation(self):
        for args in (["--prompt", " "], ["--prompt", "声" * 10001],
                     ["--prompt", "a", "--speech-rate", "101"],
                     ["--prompt", "a", "--loudness-rate", "-51"],
                     ["--prompt", "a", "--pitch-rate", "-13"],
                     ["--prompt", "a", "--idempotency-key", "x" * 129],
                     ["--prompt", "a", "--output", "out.wav"]):
            code, _, _, requests = self.invoke(["run", "--confirm-paid", *args])
            self.assertNotEqual(code, 0)
            self.assertFalse(requests)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "text")
            path.write_text("声" * 10000, encoding="utf-8")
            code, out, _, requests = self.invoke([
                "create", "--prompt-file", str(path), "--dry-run", "--watermark",
                "--speech-rate", "-50", "--loudness-rate", "100", "--pitch-rate", "12",
            ])
            self.assertEqual(code, 0)
            self.assertFalse(requests)
            data = json.loads(out)["payload"]
            self.assertEqual(data["audio_config"], {"speech_rate": -50, "loudness_rate": 100, "pitch_rate": 12})
            self.assertTrue(data["watermark"])

    def test_paid_flag_required_and_suno_options_rejected(self):
        for flags in ([], ["--confirm-paid", "--dry-run"], ["--confirm-paid", "--version", "v6"],
                      ["--confirm-paid", "--audio-format", "m4a"], ["--confirm"]):
            with self.assertRaises(SystemExit):
                self.invoke(["create", "--prompt", "rain", *flags])

    def test_submit_once_resume_then_download_without_authorization(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(audio.time, "sleep") as sleep:
            output = Path(tmp, "sound.wav")
            content = b"RIFF0000WAVEdata"
            code, out, err, requests = self.invoke([
                "run", "--prompt", "rain", "--confirm-paid", "--idempotency-key", "once",
                "--audio-format", "wav", "--output", str(output),
            ], [json.dumps(ACCEPTED), json.dumps(task("processing")),
                json.dumps(task(cost_rmb=0.01)), content])
            self.assertEqual(code, 0, err)
            self.assertEqual(json.loads(out)["cost_rmb"], 0.01)
            self.assertEqual(output.read_bytes(), content)
            self.assertIn(TASK, err)
            self.assertEqual([req.get_method() for req in requests], ["POST", "GET", "GET", "GET"])
            self.assertEqual(requests[0].get_header("Idempotency-key"), "once")
            self.assertEqual(json.loads(requests[0].data),
                             {"model": "seed-audio-1.5", "prompt": "rain", "audio_format": "wav"})
            self.assertEqual(requests[1].full_url, audio.ROOT + "/tasks/" + TASK)
            self.assertEqual(requests[-1].full_url, SIGNED)
            self.assertIsNone(requests[-1].get_header("Authorization"))
            sleep.assert_called_once_with(10)
            code, _, _, requests = self.invoke([
                "run", "--prompt", "rain", "--output", str(output), "--audio-format", "wav", "--confirm-paid",
            ])
            self.assertNotEqual(code, 0)
            self.assertFalse(requests)

    def test_uncertain_submission_preserves_key_and_does_not_retry(self):
        code, _, err, requests = self.invoke(
            ["create", "--prompt", "rain", "--confirm-paid"], [TimeoutError()])
        self.assertNotEqual(code, 0)
        self.assertEqual(len(requests), 1)
        self.assertIn(requests[0].get_header("Idempotency-key"), err)
        self.assertEqual(json.loads(err.splitlines()[-1])["stage"], "submission")

    def test_recovery_handles_wrong_model_and_unsettled_tasks(self):
        for state in (task("failed"), task("unknown"), task(model="suno"), task(id="mus_other")):
            code, _, _, requests = self.invoke(["poll", TASK, "--wait"], [json.dumps(state)])
            self.assertNotEqual(code, 0)
            self.assertEqual(len(requests), 1)
            self.assertEqual(requests[0].get_method(), "GET")
        code, _, err, requests = self.invoke(
            ["poll", TASK, "--wait", "--max-wait", "1"], [json.dumps(task("pending"))])
        self.assertNotEqual(code, 0)
        self.assertIn("timed out", err)
        self.assertEqual(len(requests), 1)

    def test_download_requeries_original_and_rejects_invalid_responses(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp, "sound.mp3")
            args = ["download", TASK, "--output", str(output)]
            bad = task(result={"music": [{"audio_url": "http://example.com/file"}]})
            for responses in ([json.dumps(bad)], [json.dumps(task()), b"not audio"]):
                code, _, _, requests = self.invoke(args, responses)
                self.assertNotEqual(code, 0)
                self.assertFalse(output.exists())
            code, _, _, requests = self.invoke(args, [json.dumps(task()), b"ID3testaudio"])
            self.assertEqual(code, 0)
            self.assertEqual([r.get_method() for r in requests], ["GET", "GET"])
            self.assertEqual(output.read_bytes(), b"ID3testaudio")


if __name__ == "__main__":
    unittest.main()
