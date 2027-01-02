"""Run every documented 3D generation preview from an unrelated project."""

import base64
import json
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHARED = "icodeeasy-3d-generations"
MODELS = {
    "hunyuan-3d-3-6-icodeeasy": "hy-3d-3.6",
    "hunyuan-3d-3-6-flash-icodeeasy": "hy-3d-3.6-flash",
    "tripo-h3-1-icodeeasy": "tripo-h3.1",
    "tripo-h3-5-icodeeasy": "tripo-h3.5",
    "tripo-p1-icodeeasy": "tripo-p1",
    "tripo-p2-icodeeasy": "tripo-p2",
}
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAIAAAACAAQAAAADrRVxmAAAAGUlEQVR4nGNgGAWjYBSMglEwCkbB"
    "KKAvAAAIgAABVbZk+AAAAABJRU5ErkJggg=="
)  # 128 × 128 (Hunyuan minimum)


class InstalledSkillTests(unittest.TestCase):
    def test_documented_generation_previews(self):
        for skill, model in MODELS.items():
            with self.subTest(skill=skill), tempfile.TemporaryDirectory() as root:
                installed = Path(root) / "skills"
                for name in (SHARED, skill):
                    shutil.copytree(ROOT / name, installed / name)
                project = Path(root) / "project"
                (project / "out/models").mkdir(parents=True)
                body = (installed / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(f"name: {skill}\n", body)
                samples = re.findall(r"```json\n(.*?)\n```", body, re.DOTALL)
                hunyuan = model in ("hy-3d-3.6", "hy-3d-3.6-flash")
                has_multiview_example = hunyuan or model == "tripo-h3.5"
                self.assertEqual(len(samples), 2 if has_multiview_example else 1)

                runner, args = self.preview_command(installed, body)
                filename = model.replace(".", "-")
                request = project / "out/models" / f"{filename}.json"
                self.assertEqual(project / args[args.index("--request") + 1], request)
                self.assertEqual(project / args[args.index("--output") + 1], request.with_suffix(".glb"))

                inputs = []
                for index, sample in enumerate(samples):
                    with self.subTest(example=index + 1):
                        request.write_text(sample, encoding="utf-8")
                        expected = json.loads(sample)
                        self.assertEqual(expected["model"], model)
                        inputs.extend(field for field in ("prompt", "image_views") if field in expected)
                        if hunyuan:
                            self.assertIs(expected["texture"], False)
                            self.assertEqual(expected["options"]["generate_type"],
                                             "Normal" if "prompt" in expected else "Geometry")
                        self.check_preview(project, runner, args, expected)
                        self.assertFalse(request.with_suffix(".glb").exists())
                if has_multiview_example:
                    self.assertCountEqual(inputs, ["prompt", "image_views"])
                if hunyuan:
                    (project / "reference.png").write_bytes(PNG)
                    request.write_text(json.dumps({"model": model, "texture": False}), encoding="utf-8")
                    self.check_preview(project, runner, [*args, "--image-file", "./reference.png"],
                                       {"model": model, "texture": False, "image_base64": "<base64 image>"})

    def preview_command(self, installed, body):
        # Some blocks also contain a live quote command. Never execute the shell block.
        commands = [
            shlex.split(line)
            for block in re.findall(r"```bash\n(.*?)\n```", body, re.DOTALL)
            for line in block.replace("\\\n", " ").splitlines()
            if "--dry-run" in line
        ]
        self.assertEqual(len(commands), 1)
        python, script, *args = commands[0]
        self.assertEqual(python, "python3")
        self.assertEqual(script, f"/absolute/path/to/{SHARED}/scripts/model3d_task.py")
        runner = installed / Path(script).relative_to("/absolute/path/to")
        self.assertEqual(args[0], "run")
        self.assertIn("--dry-run", args)
        self.assertNotIn("--confirm-paid", args)
        return runner, args

    def check_preview(self, project, runner, args, expected):
        result = subprocess.run(
            [sys.executable, str(runner), *args], cwd=project, env={},
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        preview = json.loads(result.stdout)
        self.assertTrue(preview["dry_run"])
        self.assertEqual(preview["method"], "POST")
        self.assertEqual(preview["url"], "https://api.icodeeasy.ai/v1/3d/generations")
        self.assertEqual(preview["payload"], expected)


if __name__ == "__main__":
    unittest.main()
