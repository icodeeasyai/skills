#!/usr/bin/env python3
"""Create or run a Gemini Omni 1.1 Flash video task."""

from __future__ import annotations

import argparse

from _omni import validate_frames
from _video_common import StandardModelSpec, UserError, run_standard_model


def validate(args: argparse.Namespace) -> None:
    validate_frames(args)
    if len(args.reference_image) not in (0, 1, 3):
        raise UserError("Gemini Omni 1.1 Flash accepts one or three reference images.")


MODEL_SPEC = StandardModelSpec(
    canonical_id="gemini-omni-1.1-flash",
    resolution_choices=("360p", "720p", "1080p", "4k"),
    default_resolution="720p",
    ratio_choices=("16:9", "9:16"),
    default_ratio="16:9",
    duration_choices=(4, 6, 8, 10),
    default_duration=6,
    supports_audio=False,
    default_audio=None,
    supports_first_frame=True,
    supports_last_frame=False,
    max_reference_images=3,
    reference_image_role="reference_image",
    owned_assets=True,
    validate=validate,
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
