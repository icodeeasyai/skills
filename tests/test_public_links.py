"""Offline checks against the public catalog and the sections present in static HTML."""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "?utm_source=icodeeasy_skills&utm_medium=owned"

# Model slug, API guide, embedded playground, dedicated skill directories.
CATALOG = [
    ("gpt-image-2-6-flare", "model-gpt-image-2-6-flare", True, ('image26-flare-icodeeasy', 'image26-gif-flare-icodeeasy')),
    ("doubao-seedance-2-5", "model-doubao-seedance-2-5", True, ('seedance-2-5-icodeeasy',)),
    ("gpt-image-2", "model-gpt-image-2", True, ('image2-icodeeasy',)),
    ("gpt-image-2-original", "model-gpt-image-2-original", True, ('image2-original-icodeeasy',)),
    ("gpt-image-2-5-flare", "model-gpt-image-2-5-flare", True, ('image25-flare-icodeeasy',)),
    ("gpt-image-2-5-flare-original", "model-gpt-image-2-5-flare-original", True, ('image25-flare-original-icodeeasy',)),
    ("doubao-seedream-5-0-lite", "model-doubao-seedream-5-0-lite", True, ('seedream-5-0-lite-icodeeasy',)),
    ("gpt-image-2-5-sunburst", "model-gpt-image-2-5-sunburst", True, ('image25-sunburst-icodeeasy',)),
    ("gpt-image-2-5-sunburst-original", "model-gpt-image-2-5-sunburst-original", True, ('image25-sunburst-original-icodeeasy',)),
    ("gpt-image-2-6-flare-original", "model-gpt-image-2-6-flare-original", True, ('image26-flare-original-icodeeasy', 'image26-gif-flare-original-icodeeasy')),
    ("gpt-image-2-6-sunburst", "model-gpt-image-2-6-sunburst", True, ('image26-sunburst-icodeeasy', 'image26-gif-sunburst-icodeeasy')),
    ("gpt-image-2-6-sunburst-original", "model-gpt-image-2-6-sunburst-original", True, ('image26-sunburst-original-icodeeasy', 'image26-gif-sunburst-original-icodeeasy')),
    ("gemini-nano-banana-3", "model-gemini-nano-banana-3", True, ('gemini-nano-banana-3-icodeeasy',)),
    ("flux-2-pro", "model-flux-2-pro", True, ('flux-2-pro-icodeeasy',)),
    ("nai-diffusion-5-full", "model-nai-diffusion-5-full", True, ('novelai-v5-full-icodeeasy',)),
    ("nai-diffusion-5-curated", "model-nai-diffusion-5-curated", True, ('novelai-v5-curated-icodeeasy',)),
    ("nai-diffusion-4-5-full", "model-nai-diffusion-4-5-full", True, ('novelai-v4-5-full-icodeeasy',)),
    ("nai-diffusion-4-5-curated", "model-nai-diffusion-4-5-curated", True, ('novelai-v4-5-curated-icodeeasy',)),
    ("seedream-5-5", "model-seedream-5-5", True, ('seedream-5-5-icodeeasy',)),
    ("seedream-5-0-flash", "model-seedream-5-0-flash", True, ('seedream-5-0-flash-icodeeasy',)),
    ("seedream-5-0-pro", "model-seedream-5-0-pro", True, ('seedream-5-0-pro-icodeeasy',)),
    ("seedream-4-5", "model-seedream-4-5", True, ('seedream-4-5-icodeeasy',)),
    ("seedream-4-0", "model-seedream-4-0", True, ('seedream-4-0-icodeeasy',)),
    ("flux-2-max", "model-flux-2-max", True, ('flux-2-max-icodeeasy',)),
    ("flux-2-flex", "model-flux-2-flex", True, ('flux-2-flex-icodeeasy',)),
    ("flux-3-image", "model-flux-3-image", True, ('flux-3-image-icodeeasy',)),
    ("flux-3-image-klein", "model-flux-3-image-klein", True, ('flux-3-image-klein-icodeeasy',)),
    ("doubao-seedance-2-5-flash", "model-doubao-seedance-2-5-flash", True, ('seedance-2-5-flash-icodeeasy',)),
    ("doubao-seedance-2-0", "model-doubao-seedance-2-0", True, ('seedance-2-0-icodeeasy',)),
    ("doubao-seedance-2-0-fast", "model-doubao-seedance-2-0-fast", True, ('seedance-2-0-fast-icodeeasy',)),
    ("doubao-seedance-2-0-mini", "model-doubao-seedance-2-0-mini", True, ('seedance-2-0-mini-icodeeasy',)),
    ("doubao-seedance-1-5-pro", "model-doubao-seedance-1-5-pro", True, ('seedance-1-5-pro-icodeeasy',)),
    ("minimax-h3", "model-minimax-h3", True, ('minimax-h3-icodeeasy',)),
    ("suno", "music-generation", True, ('suno-v6-icodeeasy', 'suno-v6-mini-icodeeasy', 'suno-v6-wild-icodeeasy')),
    ("speech-2-8-hd", "speech-2-8-hd", False, ('speech-2-8-hd-icodeeasy',)),
    ("qwen3-tts-flash", "qwen3-tts-flash", False, ('qwen3-tts-flash-icodeeasy',)),
    ("cosyvoice-v3-flash", "cosyvoice-v3-flash", False, ('cosyvoice-v3-flash-icodeeasy',)),
    ("elevenlabs-sfx-v3", "elevenlabs-sfx-v3", False, ('elevenlabs-sfx-v3-icodeeasy',)),
    ("eleven-v3", "eleven-v3", False, ('eleven-v3-icodeeasy',)),
    ("eleven-v4", "eleven-v4", False, ('eleven-v4-icodeeasy',)),
    ("eleven-multilingual-v2", "eleven-multilingual-v2", False, ('eleven-multilingual-v2-icodeeasy',)),
    ("tripo-h3-1", "tripo-h3-1", False, ('tripo-h3-1-icodeeasy',)),
    ("tripo-h3-5", "tripo-h3-5", False, ('tripo-h3-5-icodeeasy',)),
    ("tripo-p1", "tripo-p1", False, ('tripo-p1-icodeeasy',)),
    ("tripo-p2", "tripo-p2", False, ('tripo-p2-icodeeasy',)),
    ("hy-3d-3-1", "hy-3d-3-1", False, ('hunyuan-3d-3-1-icodeeasy',)),
    ("hy-3d-3-0", "hy-3d-3-0", False, ('hunyuan-3d-3-0-icodeeasy',)),
    ("hy-3d-express", "hy-3d-express", False, ('hunyuan-3d-express-icodeeasy',)),
]


class PublicLinks(unittest.TestCase):
    def test_model_resources(self):
        for slug, guide, trial, skills in CATALOG:
            model = f"https://icodeeasy.ai/models/{slug}/{SOURCE}"
            expected = {model + "#pricing", f"https://icodeeasy.ai/docs/{guide}/{SOURCE}"}
            if trial:
                expected.add(model + "#playground")
            for skill in skills:
                with self.subTest(skill=skill):
                    body = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
                    links = re.findall(r"\]\((https://icodeeasy\.ai/[^)]+)\)", body)
                    if skill.startswith("novelai-"):
                        expected.add(f"https://icodeeasy.ai/docs/novelai/{SOURCE}")
                    if skill.startswith("eleven"):
                        self.assertEqual(set(links), {url.replace(".ai/", ".ai/en/") for url in expected})
                    else:
                        self.assertEqual(set(links), expected)

    def test_shared_runners_link_to_public_guides(self):
        for runner, prefix, guide in [
            ("icodeeasy-image-generations", "", "image-generation"),
            ("icodeeasy-video-generations", "/en", "video-generation"),
            ("icodeeasy-3d-generations", "", "3d-generation"),
            ("elevenlabs-audio-icodeeasy", "/en", "speech-generation"),
        ]:
            body = (ROOT / runner / "SKILL.md").read_text(encoding="utf-8")
            for path in (f"/docs/{guide}/", "/pricing/"):
                self.assertIn(f"](https://icodeeasy.ai{prefix}{path}{SOURCE})", body, runner)

    def test_readme_examples(self):
        for filename, prefix in (("README.md", ""), ("README.en.md", "/en")):
            body = (ROOT / filename).read_text(encoding="utf-8")
            for slug, guide, trial, skills in CATALOG:
                if slug not in ("gpt-image-2-6-sunburst", "doubao-seedance-2-5-flash", "elevenlabs-sfx-v3", "hy-3d-3-0"):
                    continue
                model = f"https://icodeeasy.ai{prefix}/models/{slug}/{SOURCE}"
                self.assertIn(f"]({model}#pricing)", body)
                self.assertIn(f"](https://icodeeasy.ai{prefix}/docs/{guide}/{SOURCE})", body)
                if trial:
                    self.assertIn(f"]({model}#playground)", body)
            commands = re.findall(r"^python3 (.+ --dry-run)$", body, re.MULTILINE)
            self.assertEqual(len(commands), 3)
            for command, (script, expected) in zip(commands, [
                ("icodeeasy-image-generations/scripts/generate_image26.py",
                 {"model": "gpt-image-2.6-sunburst", "image_size": "1K", "output_format": "png"}),
                ("icodeeasy-video-generations/scripts/doubao_seedance_2_5_flash.py",
                 {"model": "doubao-seedance-2-5-flash", "duration": 6, "ratio": "16:9"}),
                ("elevenlabs-audio-icodeeasy/scripts/generate_audio.py",
                 {"model": "elevenlabs-sfx-v3", "duration_seconds": 5, "loop": True}),
            ]):
                args = shlex.split(command)
                self.assertEqual(args[0], script)
                self.assertNotIn("--confirm-paid", args)
                result = subprocess.check_output([sys.executable, *args], cwd=ROOT,
                                                 env={"PATH": os.defpath}, text=True)
                data = json.loads(result)
                payload = data.get("payload", data.get("request", data))
                self.assertEqual({key: payload[key] for key in expected}, expected)
