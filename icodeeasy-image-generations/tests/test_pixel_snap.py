"""Run the bundled Pixel Snap CLI offline from a separate user project."""

import base64
from pathlib import Path
import re
import shlex
import shutil
import struct
import subprocess
import tempfile
import unittest

from test_reference_preprocessing import make_png


ROOT = Path(__file__).resolve().parents[2]
SHARED = "icodeeasy-image-generations"
RUNNER = Path(SHARED, "scripts", "pixel_snap.mjs")
NODE = shutil.which("node")
MAGICK = shutil.which("magick")
JPEG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAMCAgICAgMCAgIDAwMDBAYEBAQEBAgGBgUGCQgKCgkICQ"
    "kKDA8MCgsOCwkJDRENDg8QEBEQCgwSExIQEw8QEBD/wAALCAAIAAgBAREA/8QAFAABAAAAAAAAAAAA"
    "AAAAAAAAA//EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AJ//Z"
)
# An 8x4 JPEG with EXIF orientation 6 should display as 4x8 after rotation.
EXIF = bytes.fromhex("ffe1002245786966000049492a0008000000010012010300010000000600000000000000")
ROTATED = JPEG[:2] + EXIF + JPEG[2:].replace(b"\x08\x00\x08\x00\x08", b"\x08\x00\x04\x00\x08")
WEBP = base64.b64decode("UklGRiQAAABXRUJQVlA4IBgAAABQAQCdASoIAAQAAIAOJaQABHQAAP7K+AA=")


class PixelSnapCatalogTests(unittest.TestCase):
    def test_all_still_image_skills_link_to_the_installed_script(self):
        for readme in ("README.md", "README.en.md"):
            body = (ROOT / readme).read_text(encoding="utf-8")
            block = re.search(r"^  set -- (icodeeasy-image-generations .+?)\n  curl ", body, re.M | re.S)
            self.assertIn(RUNNER.as_posix(), body)
            for name in shlex.split(block.group(1).replace("\\\n", " ")):
                with self.subTest(skill=name):
                    skill = (ROOT / name / "SKILL.md").read_text(encoding="utf-8")
                    if name == SHARED:
                        self.assertIn("scripts/pixel_snap.mjs", skill)
                    elif "-gif-" in name:
                        self.assertNotIn("pixel_snap.mjs", skill)
                    else:
                        self.assertIn(f"](../{RUNNER.as_posix()})", skill)


@unittest.skipUnless(NODE, "Pixel Snap requires Node.js")
class PixelSnapTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        installed = root / "installed skills"
        shutil.copytree(ROOT / SHARED, installed / SHARED)
        self.script = installed / RUNNER
        self.project = root / "project"
        self.project.mkdir()
        self.source = self.project / "source file.png"
        self.source.write_bytes(make_png(96, 64, alpha=True))
        self.output = self.project / "snapped.png"

    def invoke(self, *args, path=""):
        return subprocess.run(
            [NODE, str(self.script), *args], cwd=self.project,
            env={"PATH": path}, capture_output=True, text=True, timeout=10,
        )

    def test_local_png_and_jpeg_with_auto_and_manual_pixel_sizes(self):
        for source, data, options, dimensions in (
            (self.source, self.source.read_bytes(), ["--colors", "16", "--pixel-size", "8"], (12, 8)),
            (self.project / "input.jpeg", JPEG, [], (8, 8)),
            (self.project / "input.jpeg", JPEG, ["--colors", "1", "--pixel-size", "3.5"], (3, 3)),
        ):
            with self.subTest(options=options):
                source.write_bytes(data)
                result = self.invoke(source.name, self.output.name, *options)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(str(self.output.resolve()), result.stdout)
                png = self.output.read_bytes()
                self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertEqual(struct.unpack(">II", png[16:24]), dimensions)
                self.assertEqual(source.read_bytes(), data)
                self.output.unlink()

    @unittest.skipUnless(MAGICK, "Optional ImageMagick decoder")
    def test_local_conversion_preserves_orientation_and_original(self):
        for data, dimensions in ((ROTATED, (4, 8)), (WEBP, (8, 4))):
            with self.subTest(dimensions=dimensions):
                self.source.write_bytes(data)
                result = self.invoke(self.source.name, self.output.name, path=str(Path(MAGICK).parent))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(struct.unpack(">II", self.output.read_bytes()[16:24]), dimensions)
                self.assertEqual(self.source.read_bytes(), data)
                self.output.unlink()

    def test_no_decoder_prompts_for_a_local_png_instead_of_dropping_rotation(self):
        for data in (ROTATED, WEBP):
            with self.subTest(signature=data[:4]):
                self.source.write_bytes(data)
                result = self.invoke(self.source.name, self.output.name)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("correctly oriented still PNG", result.stderr)
                self.assertFalse(self.output.exists())

    def test_non_square_4k_and_inclusive_pixel_limit_before_decode(self):
        # Use header-only fixtures. Invalid spacing stops before allocating a 4K image.
        png = self.source.read_bytes()
        for width, height in ((3392, 5056), (6000, 3000), (6000, 3001)):
            with self.subTest(width=width, height=height):
                self.source.write_bytes(png[:16] + struct.pack(">II", width, height) + png[24:])
                result = self.invoke(self.source.name, self.output.name, "--pixel-size", "0")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("--pixel-size" if width * height <= 18_000_000 else "dimensions", result.stderr)
                self.assertFalse(self.output.exists())

    def test_never_overwrite_an_input_or_an_existing_output(self):
        self.output.write_bytes(b"keep")
        for destination in (self.source, self.output):
            with self.subTest(destination=destination):
                before = destination.read_bytes()
                result = self.invoke(self.source.name, destination.name)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(destination.read_bytes(), before)

    def test_reject_invalid_requests_before_writing(self):
        for args in ([], ["missing.png", self.output.name], [self.source.name, "result.jpg"],
                     *([self.source.name, self.output.name, "--colors", value] for value in ("0", "2.5", "257")),
                     *([self.source.name, self.output.name, "--pixel-size", value] for value in ("0", "33", "NaN"))):
            with self.subTest(args=args):
                result = self.invoke(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue(result.stderr)
                self.assertEqual(list(self.project.iterdir()), [self.source])

    def test_reject_animation_and_oversized_or_broken_inputs_by_content(self):
        for contents, error in (
            (b"GIF89a", "PNG"),
            (make_png(24, 24, animated=True), "APNG"),
            (b"RIFF\x16\0\0\0WEBPVP8X\x0a\0\0\0\x02" + bytes(9), "Animated WebP"),
            (JPEG[:2] + bytes.fromhex("ffe200064d504600") + JPEG[2:], "Multi-picture"),
            (make_png(2, 8), "dimensions"),
            (make_png(10001, 8), "dimensions"),
            (make_png(64, 64)[:16] + struct.pack(">II", 5000, 5000) + make_png(64, 64)[24:], "dimensions"),
            (JPEG[:16], "JPEG"),
        ):
            with self.subTest(error=error):
                self.source.write_bytes(contents)
                result = self.invoke(self.source.name, self.output.name)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(error, result.stderr)
                self.assertFalse(self.output.exists())
        with self.source.open("wb") as large:
            large.truncate(100 * 1024 * 1024 + 1)
        result = self.invoke(self.source.name, self.output.name)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("100 MiB", result.stderr)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
