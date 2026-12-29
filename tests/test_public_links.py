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
    ("gemini-nano-banana-3-ext", "model-gemini-nano-banana-3-ext", True, ('gemini-nano-banana-3-ext-icodeeasy',)),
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
    ("kling-v4-flash", "model-kling-v4-flash", True, ('kling-v4-flash-icodeeasy',)),
    ("muse-image", "model-muse-image", True, ('muse-image-icodeeasy',)),
    ("hy-image-v3-5-preview", "model-hy-image-v3-5-preview", True, ('hy-image-v3-5-preview-icodeeasy',)),
    ("qwen-image-3-0", "model-qwen-image-3-0", True, ('qwen-image-3-0-icodeeasy',)),
    ("qwen-image-3-0-pro", "model-qwen-image-3-0-pro", True, ('qwen-image-3-0-pro-icodeeasy',)),
    ("grok-imagine-2-0-fast", "model-grok-imagine-2-0-fast", True, ('grok-imagine-2-0-fast-icodeeasy',)),
    ("grok-imagine-image-2-0", "model-grok-imagine-image-2-0", True, ('grok-imagine-image-2-0-icodeeasy',)),
    ("gemini-3-1-flash-image-preview", "model-gemini-3-1-flash-image-preview", True, ('gemini-3-1-flash-image-preview-icodeeasy',)),
    ("gemini-3-1-flash-lite-image", "model-gemini-3-1-flash-lite-image", True, ('gemini-3-1-flash-lite-image-icodeeasy',)),
    ("gemini-2-5-flash-image", "model-gemini-2-5-flash-image", True, ('gemini-2-5-flash-image-icodeeasy',)),
    ("grok-imagine-1-0", "model-grok-imagine-1-0", True, ('grok-imagine-1-0-icodeeasy',)),
    ("gemini-3-pro-image-preview", "model-gemini-3-pro-image-preview", True, ('gemini-3-pro-image-preview-icodeeasy',)),
    ("gemini-nano-banana-2-1", "model-gemini-nano-banana-2-1", True, ('gemini-nano-banana-2-1-icodeeasy',)),
    ("midjourney", "model-midjourney", True, ('midjourney-icodeeasy',)),
    ("minimax-h3-image", "model-minimax-h3-image", True, ('minimax-h3-image-icodeeasy',)),
    ("minimax-h3-image-highspeed", "model-minimax-h3-image-highspeed", True, ('minimax-h3-image-highspeed-icodeeasy',)),
    ("doubao-seedance-2-6", "model-doubao-seedance-2-6", True, ('seedance-2-6-icodeeasy',)),
    ("doubao-seedance-2-6-flash", "model-doubao-seedance-2-6-flash", True, ('seedance-2-6-flash-icodeeasy',)),
    ("kling-v2-6", "model-kling-v2-6", True, ('kling-v2-6-icodeeasy',)),
    ("kling-3-0-turbo", "model-kling-3-0-turbo", True, ('kling-3-0-turbo-icodeeasy',)),
    ("kling-v3", "model-kling-v3", True, ('kling-v3-icodeeasy',)),
    ("kling-v3-omni", "model-kling-v3-omni", True, ('kling-v3-omni-icodeeasy',)),
    ("kling-video-o1", "model-kling-video-o1", True, ('kling-video-o1-icodeeasy',)),
    ("kling-v2-6-motion-control", "model-kling-v2-6-motion-control", True, ('kling-v2-6-motion-control-icodeeasy',)),
    ("kling-v3-motion-control", "model-kling-v3-motion-control", True, ('kling-v3-motion-control-icodeeasy',)),
    ("grok-imagine-1-5-video", "model-grok-imagine-1-5-video", True, ('grok-imagine-1-5-video-icodeeasy',)),
    ("kling-v4", "model-kling-v4", True, ('kling-v4-icodeeasy',)),
    ("flux-3-video", "model-flux-3-video", True, ('flux-3-video-icodeeasy',)),
    ("viduq4-preview", "model-viduq4-preview", True, ('viduq4-preview-icodeeasy',)),
    ("viduq3", "model-viduq3", True, ('viduq3-icodeeasy',)),
    ("viduq3-pro", "model-viduq3-pro", True, ('viduq3-pro-icodeeasy',)),
    ("viduq3-turbo", "model-viduq3-turbo", True, ('viduq3-turbo-icodeeasy',)),
    ("viduq3-mix", "model-viduq3-mix", True, ('viduq3-mix-icodeeasy',)),
    ("gemini-omni-1-1-flash", "model-gemini-omni-1-1-flash", True, ('gemini-omni-1-1-flash-icodeeasy',)),
    ("gemini-omni-flash-preview", "model-gemini-omni-flash-preview", True, ('gemini-omni-flash-preview-icodeeasy',)),
    ("gemini-omni-1-2-flash", "model-gemini-omni-1-2-flash", True, ('gemini-omni-1-2-flash-icodeeasy',)),
    ("veo3-1-fast", "model-veo3-1-fast", True, ('veo3-1-fast-icodeeasy',)),
    ("wan3-0-video", "model-wan3-0-video", True, ('wan3-0-video-icodeeasy',)),
    ("kling-v4-5-preview", "model-kling-v4-5-preview", True, ('kling-v4-5-preview-icodeeasy',)),
    ("happywan", "model-happywan", True, ('happywan-icodeeasy',)),
    ("happywan-prime", "model-happywan-prime", True, ('happywan-prime-icodeeasy',)),
    ("pixverse-v7", "model-pixverse-v7", True, ('pixverse-v7-icodeeasy',)),
    ("seed-audio-1-5", "music-generation", True, ('seed-audio-1-5-icodeeasy',)),
    ("tripo-h3-1", "tripo-h3-1", False, ('tripo-h3-1-icodeeasy',)),
    ("tripo-h3-5", "tripo-h3-5", False, ('tripo-h3-5-icodeeasy',)),
    ("tripo-p1", "tripo-p1", False, ('tripo-p1-icodeeasy',)),
    ("tripo-p2", "tripo-p2", False, ('tripo-p2-icodeeasy',)),
    ("hy-3d-3-1", "hy-3d-3-1", False, ('hunyuan-3d-3-1-icodeeasy',)),
    ("hy-3d-3-0", "hy-3d-3-0", False, ('hunyuan-3d-3-0-icodeeasy',)),
    ("hy-3d-express", "hy-3d-express", False, ('hunyuan-3d-express-icodeeasy',)),
]


class PublicLinks(unittest.TestCase):
    def test_install_commands_include_every_skill_once_with_its_runner(self):
        catalog = {name for _, _, _, names in CATALOG for name in names}
        runners = {"icodeeasy-image-generations", "icodeeasy-3d-generations",
                   "icodeeasy-video-generations", "elevenlabs-audio-icodeeasy"}
        self.assertSetEqual({p.parent.name for p in ROOT.glob("*/SKILL.md")}, catalog | runners)
        for filename in ("README.md", "README.en.md"):
            body = (ROOT / filename).read_text(encoding="utf-8")
            blocks = re.findall(r"^  set -- (.+?)\n  curl ", body, re.DOTALL | re.MULTILINE)
            self.assertEqual(len(blocks), 3, filename)
            installed = []
            for block in blocks:
                group = shlex.split(block.replace("\\\n", " "))
                installed.extend(group)
                for name in group:
                    skill = (ROOT / name / "SKILL.md").read_text(encoding="utf-8")
                    self.assertIn(f"name: {name}\n", skill)
                    if name in catalog:
                        self.assertIn(f"]({name}/SKILL.md)", body, filename)
                    for runner in runners:
                        if f"../{runner}/" in skill:
                            self.assertIn(runner, group, name)
            self.assertCountEqual(installed, catalog | runners, filename)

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
