import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from email.message import Message
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "elevenlabs-audio-icodeeasy" / "scripts" / "generate_audio.py"
SPEECH = "/v1/audio/speech"
SOUND_EFFECTS = "/v1/audio/sound-effects"
MODELS = {
    "eleven-v3": (SPEECH, ("--stability", "0", "--language-code", "zh"), {"stability": 0, "language_code": "zh"}),
    "eleven-v4": (SPEECH, ("--similarity-boost", "1", "--seed", "0"), {"similarity_boost": 1, "seed": 0}),
    "eleven-multilingual-v2": (SPEECH, ("--style", "0.6", "--speed", "0.7"), {"style": 0.6, "speed": 0.7}),
    "elevenlabs-sfx-v3": (
        SOUND_EFFECTS,
        ("--duration-seconds", "5", "--loop", "--prompt-influence", "0"),
        {"duration_seconds": 5, "loop": True, "prompt_influence": 0},
    ),
}
TEXT = '说：“你好”。\nHello.'
AUDIO = b"ID3\x04\x00\x00\x00\x00\x00\x04\xff\xfb"


def run_cli(*args):
    environment = dict(os.environ)
    environment.pop("ICODEEASY_API_KEY", None)
    return subprocess.run([sys.executable, str(SCRIPT), *args], env=environment, capture_output=True, text=True)


def load_script():
    spec = importlib.util.spec_from_file_location("generate_elevenlabs_audio", SCRIPT)
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    return script


class AudioResponse(io.BytesIO):
    status = 200

    def __init__(self, audio=AUDIO, content_type="audio/mpeg", size=None):
        super().__init__(audio)
        self.headers = Message()
        self.headers["Content-Type"] = content_type
        self.headers["Content-Length"] = str(len(audio) if size is None else size)
        self.headers["X-Request-Id"] = "fixture-id"


class AudioSkillTests(unittest.TestCase):
    def test_every_skill_installs_with_and_invokes_the_companion(self):
        for model in MODELS:
            with self.subTest(model=model):
                name = f"{model}-icodeeasy"
                content = (ROOT / name / "SKILL.md").read_text()
                self.assertIn(f"name: {name}\n", content)
                self.assertIn("description: Use when ", content)
                self.assertIn("../elevenlabs-audio-icodeeasy/scripts/generate_audio.py", content)
                self.assertIn(f"--model {model} ", content)
                self.assertIn("--dry-run", content)

    def test_dry_run_keeps_exact_model_input_unicode_and_options(self):
        for model, (path, args, options) in MODELS.items():
            with self.subTest(model=model):
                result = run_cli("--model", model, "--text", TEXT, *args, "--dry-run")
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads(result.stdout)
                self.assertEqual(data["url"], f"https://api.icodeeasy.ai{path}")
                request = {"model": model, **options}
                if path == SPEECH:
                    request.update(input=TEXT, voice="Rachel", response_format="mp3")
                else:
                    request["text"] = TEXT
                self.assertEqual(data["request"], request)

    def test_official_backup_hosts_in_dry_run(self):
        for region in ("jp", "us", "sg", "hk"):
            host = f"{region}.icodeeasy.ai"
            with self.subTest(host=host):
                result = run_cli("--model", "eleven-v3", "--text", TEXT, "--host", host, "--dry-run")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)["url"], f"https://{host}{SPEECH}")

    def test_missing_confirmation_or_key_prevents_paid_request(self):
        result = run_cli("--model", "eleven-v3", "--text", TEXT)
        self.assertEqual(result.returncode, 2)
        self.assertIn("--dry-run", result.stderr)
        self.assertIn("--confirm-paid", result.stderr)
        result = run_cli("--model", "eleven-v3", "--text", TEXT, "--confirm-paid")
        self.assertEqual(result.returncode, 2)
        self.assertIn("ICODEEASY_API_KEY", result.stderr)

    def test_rejects_unsupported_options_and_invalid_boundaries(self):
        cases = (
            ("eleven-v3", ("--seed", "1"), "--seed"),
            ("eleven-v3", ("--similarity-boost", "0"), "--similarity-boost"),
            ("eleven-v3", ("--stability", "nan"), "--stability"),
            ("eleven-v4", ("--seed", "4294967296"), "--seed"),
            ("eleven-v4", ("--language-code", "en-US"), "--language-code"),
            ("eleven-multilingual-v2", ("--speed", "0.6"), "--speed"),
            ("elevenlabs-sfx-v3", (), "--duration-seconds"),
            ("elevenlabs-sfx-v3", ("--duration-seconds", "3.1"), "--duration-seconds"),
            ("elevenlabs-sfx-v3", ("--duration-seconds", "31"), "--duration-seconds"),
            ("elevenlabs-sfx-v3", ("--duration-seconds", "1", "--voice", "Rachel"), "--voice"),
            ("eleven-v3", ("--host", "example.com"), "--host"),
        )
        for model, args, error in cases:
            with self.subTest(model=model, args=args):
                result = run_cli("--model", model, "--text", TEXT, *args, "--dry-run")
                self.assertEqual(result.returncode, 2)
                self.assertIn(error, result.stderr)

    def test_model_text_limits_include_unicode_boundary(self):
        for model, length in (("eleven-v3", 5000), ("eleven-v4", 5000), ("eleven-multilingual-v2", 10000), ("elevenlabs-sfx-v3", 450)):
            with self.subTest(model=model):
                command = ["--model", model, "--dry-run"]
                if model == "elevenlabs-sfx-v3":
                    command.extend(("--duration-seconds", "30"))
                result = run_cli(*command, "--text", "好" * length)
                self.assertEqual(result.returncode, 0, result.stderr)
                result = run_cli(*command, "--text", "好" * (length + 1))
                self.assertEqual(result.returncode, 2)
                self.assertIn(f"{length} Unicode", result.stderr)

    def test_utf8_text_file_preserves_newlines(self):
        text = "你好\r\nHello!\n"
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "lines.txt"
            path.write_bytes(text.encode("utf-8"))
            result = run_cli("--model", "eleven-v3", "--text-file", str(path), "--dry-run")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["request"]["input"], text)

    def test_paid_flow_sends_one_request_and_writes_only_mp3(self):
        script = load_script()
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "effect.mp3"
            env = {"ICODEEASY_API_KEY": "test-credential"}
            actual_tempfile = tempfile.NamedTemporaryFile
            actual_link = os.link
            opened = []

            def make_tempfile(*args, **kwargs):
                file = actual_tempfile(*args, **kwargs)
                opened.append(file)
                return file

            def link_closed_file(source, target):
                self.assertTrue(opened[-1].closed)
                actual_link(source, target)

            with patch.dict(os.environ, env), patch.object(script, "build_opener") as build, \
                    patch.object(script.tempfile, "NamedTemporaryFile", side_effect=make_tempfile), \
                    patch.object(script.os, "link", side_effect=link_closed_file):
                build.return_value.open.return_value = AudioResponse()
                stdout = io.StringIO()
                with contextlib.redirect_stdout(stdout):
                    result = script.main([
                        "--model", "elevenlabs-sfx-v3", "--text", TEXT, "--duration-seconds", "2",
                        "--host", "hk.icodeeasy.ai", "--output", str(output), "--confirm-paid",
                    ])
                self.assertEqual(result, 0)
                self.assertEqual(json.loads(stdout.getvalue()), {
                    "model": "elevenlabs-sfx-v3", "output": str(output.absolute()), "request_id": "fixture-id",
                })
                self.assertEqual(output.read_bytes(), AUDIO)
                self.assertEqual(list(output.parent.iterdir()), [output])
                build.return_value.open.assert_called_once()
                request = build.return_value.open.call_args.args[0]
                self.assertEqual(request.full_url, f"https://hk.icodeeasy.ai{SOUND_EFFECTS}")
                self.assertEqual(request.get_method(), "POST")
                self.assertEqual(request.get_header("Authorization"), "Bearer test-credential")
                self.assertEqual(json.loads(request.data), {"model": "elevenlabs-sfx-v3", "text": TEXT, "duration_seconds": 2})

    def test_existing_output_prevents_paid_request(self):
        script = load_script()
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "speech.mp3"
            output.write_bytes(AUDIO)
            with patch.dict(os.environ, {"ICODEEASY_API_KEY": "test-credential"}), patch.object(script, "build_opener") as build:
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr):
                    result = script.main(["--model", "eleven-v4", "--text", TEXT, "--output", str(output), "--confirm-paid"])
                self.assertEqual(result, 1)
                self.assertIn("Output already exists", stderr.getvalue())
                self.assertEqual(output.read_bytes(), AUDIO)
                build.assert_not_called()

    def test_http_and_invalid_audio_fail_once_without_output(self):
        script = load_script()
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "speech.mp3"
            env = {"ICODEEASY_API_KEY": "test-credential"}
            validation_errors = (
                (AudioResponse(content_type="application/json"), "audio/mpeg"),
                (AudioResponse(audio=b"not an MP3 body"), "MP3"),
                (AudioResponse(size=len(AUDIO) + 1), "Content-Length"),
            )
            for response, error in validation_errors:
                with self.subTest(error=error), patch.dict(os.environ, env), patch.object(script, "build_opener") as build:
                    build.return_value.open.return_value = response
                    stderr = io.StringIO()
                    with contextlib.redirect_stderr(stderr):
                        result = script.main(["--model", "eleven-v4", "--text", TEXT, "--output", str(output), "--confirm-paid"])
                    self.assertEqual(result, 1)
                    self.assertIn(error, stderr.getvalue())
                    self.assertIn("fixture-id", stderr.getvalue())
                    self.assertFalse(output.exists())
                    self.assertEqual(list(output.parent.iterdir()), [])
                    build.return_value.open.assert_called_once()
            with patch.dict(os.environ, env), patch.object(script, "build_opener") as build:
                response = AudioResponse()
                response.headers["Location"] = "https://example.com"
                build.return_value.open.side_effect = HTTPError(
                    "https://api.icodeeasy.ai/v1/audio/speech", 302, "redirect", response.headers, response
                )
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr):
                    result = script.main(["--model", "eleven-v4", "--text", TEXT, "--output", str(output), "--confirm-paid"])
                self.assertEqual(result, 1)
                self.assertIn("HTTP 302", stderr.getvalue())
                self.assertNotIn("test-credential", stderr.getvalue())
                self.assertFalse(output.exists())
                self.assertEqual(list(output.parent.iterdir()), [])
                build.return_value.open.assert_called_once()
