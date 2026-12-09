"""Best-effort sizing for local image references in usage-billed requests."""

from __future__ import annotations

import io
import math
import shutil
import subprocess
import sys
import warnings


UPLOAD_PIXELS = 2 * 1024 * 1024
MAX_DECODE_PIXELS = 32_000_000
MAX_INPUT_BYTES = 32 * 1024 * 1024
MAX_DECODE_SIDE = 16_384
MAX_INLINE_BYTES = 10 * 1024 * 1024
FORMATS = {"image/jpeg": "JPEG", "image/png": "PNG", "image/webp": "WEBP"}
MAGICK_LIMITS = (
    "-limit", "memory", "192MiB",
    "-limit", "map", "192MiB",
    "-limit", "disk", "0",
    "-limit", "thread", "1",
    "-limit", "time", "6",
    "-limit", "width", str(MAX_DECODE_SIDE),
    "-limit", "height", str(MAX_DECODE_SIDE),
    "-limit", "area", str(MAX_DECODE_PIXELS),
    "-limit", "list-length", "2",
)


class ResizeUnavailable(Exception):
    """The original is usable, but it cannot be safely resized."""


def target_size(width: int, height: int) -> tuple[int, int]:
    pixels = width * height
    if not 0 < pixels <= MAX_DECODE_PIXELS or max(width, height) > MAX_DECODE_SIDE:
        raise ResizeUnavailable("image dimensions exceed the preprocessing limit")
    scale = min(1.0, math.sqrt(UPLOAD_PIXELS / pixels))
    return max(1, math.floor(width * scale)), max(1, math.floor(height * scale))


def resize_with_pillow(data: bytes, file_format: str) -> bytes:
    from PIL import Image, ImageOps

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            image = Image.open(io.BytesIO(data), formats=(file_format,))
        with image:
            # Preserve alpha, animation, and single-channel/mask-like references.
            if image.mode not in {"RGB", "CMYK", "YCbCr", "P"} or (
                image.info.get("transparency") is not None or getattr(image, "is_animated", False)
            ):
                return data
            size = target_size(*image.size)
            if size == image.size:
                return data
            source = image.convert("RGB") if image.mode == "P" else image
            resampling = getattr(Image, "Resampling", Image)
            scaled = source.resize(size, resampling.LANCZOS)
            resized = ImageOps.exif_transpose(scaled) or scaled
            options = {}
            if file_format in ("JPEG", "WEBP"):
                options["quality"] = 90
            if image.info.get("icc_profile"):
                options["icc_profile"] = image.info["icc_profile"]
            with io.BytesIO() as output:
                resized.save(output, format=file_format, **options)
                return output.getvalue()
    except (OSError, ValueError, SyntaxError, RuntimeError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise ResizeUnavailable("Pillow could not safely read or resize the image") from None


def resize_with_magick(data: bytes, file_format: str, executable: str) -> bytes:
    # Explicit, restricted coders keep stdin local. Check animation markers
    # before identify because its ping can report only the first frame.
    if file_format == "PNG":
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ResizeUnavailable("file contents do not match the PNG extension")
        if b"acTL" in data or b"tRNS" in data:
            return data
    elif file_format == "WEBP":
        if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
            raise ResizeUnavailable("file contents do not match the WebP extension")
        if b"ANIM" in data or b"ANMF" in data:
            return data
    else:
        if not data.startswith(b"\xff\xd8\xff"):
            raise ResizeUnavailable("file contents do not match the JPEG extension")
        if b"MPF\0" in data:
            return data

    coder = f"{file_format.lower()}:-"
    try:
        result = subprocess.run(
            [executable, "identify", *MAGICK_LIMITS, "-ping", "-format", "%w %h %[channels]\n", coder],
            input=data, capture_output=True, check=True, timeout=8,
        )
        lines = result.stdout.decode("ascii").splitlines()
        if len(lines) != 1:
            return data
        width, height, channels, *_ = lines[0].split()
        if channels not in {"rgb", "srgb", "cmyk"}:
            return data
        dimensions = int(width), int(height)
        size = target_size(*dimensions)
        if size == dimensions:
            return data
        result = subprocess.run(
            [executable, *MAGICK_LIMITS, coder, "-resize", f"{size[0]}x{size[1]}!", "-auto-orient", coder],
            input=data, capture_output=True, check=True, timeout=8,
        )
        if result.stdout:
            return result.stdout
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    raise ResizeUnavailable("ImageMagick could not safely read or resize the image")


def prepare_reference(data: bytes, mime_type: str) -> bytes:
    file_format = FORMATS.get(mime_type)
    if file_format is None:
        return data
    try:
        if len(data) > MAX_INPUT_BYTES:
            raise ResizeUnavailable("image bytes exceed the preprocessing limit")
        try:
            result = resize_with_pillow(data, file_format)
        except ImportError:
            executable = shutil.which("magick")
            if executable is None:
                raise ResizeUnavailable("install Pillow or ImageMagick to enable automatic resizing") from None
            result = resize_with_magick(data, file_format, executable)
        if result is not data and len(result) > MAX_INLINE_BYTES:
            raise ResizeUnavailable("resized image exceeds the inline reference upload limit")
    except ResizeUnavailable as exc:
        print(f"Reference image kept at original size: {exc}.", file=sys.stderr)
        return data
    if result is not data:
        print("Local reference image resized for upload. The source file was preserved.", file=sys.stderr)
    return result
