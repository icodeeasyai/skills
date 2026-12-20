#!/usr/bin/env python3
"""Create or run a PixVerse V7 video task."""

from __future__ import annotations

import argparse
from typing import Any

from _video_common import StandardModelSpec, UserError, run_standard_model


def finish_pixverse(args: argparse.Namespace, payload: dict[str, Any]) -> None:
    if args.first_frame:
        if args.reference_image:
            raise UserError("PixVerse cannot mix a first frame with reference images.")
        if args.ratio:
            raise UserError("Omit --ratio when using a PixVerse first frame.")
        payload.pop("ratio", None)
        return
    if not payload.get("prompt"):
        raise UserError("PixVerse requires a prompt unless using --first-frame.")
    if args.reference_image:
        payload["ratio"] = args.ratio or "auto"
    elif args.ratio == "auto":
        raise UserError("PixVerse --ratio auto requires --reference-image.")


MODEL_SPEC = StandardModelSpec(
    canonical_id="pixverse-v7",
    resolution_choices=("480p", "720p", "1080p", "2k"),
    default_resolution="720p",
    ratio_choices=("16:9", "4:3", "3:2", "21:9", "1:1", "9:16", "3:4", "2:3", "auto"),
    default_ratio="16:9",
    duration_choices=tuple(range(3, 61)),
    default_duration=5,
    supports_audio=True,
    default_audio=False,
    supports_first_frame=True,
    supports_last_frame=False,
    max_reference_images=30,
    reference_image_role="reference_image",
    owned_assets=True,
    optional_prompt=True,
    finish_payload=finish_pixverse,
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
