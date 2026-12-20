#!/usr/bin/env python3
"""Create or run a Wan 3.0 Video task."""

from __future__ import annotations

import argparse

from _video_common import StandardModelSpec, UserError, run_standard_model


def validate_wan(args: argparse.Namespace) -> None:
    if args.ratio == "1:1" and args.resolution != "480p":
        raise UserError("Wan 3.0 Video supports --ratio 1:1 only at 480p.")
    if args.first_frame and args.reference_image:
        raise UserError("Wan 3.0 Video accepts only one first-frame image.")


MODEL_SPEC = StandardModelSpec(
    canonical_id="wan3.0-video",
    resolution_choices=("480p", "720p", "1080p"),
    default_resolution="480p",
    ratio_choices=("16:9", "9:16", "1:1"),
    default_ratio="16:9",
    duration_choices=tuple(range(2, 31)),
    default_duration=2,
    supports_audio=False,
    default_audio=None,
    supports_first_frame=True,
    supports_last_frame=False,
    max_reference_images=1,
    reference_image_role="first_frame",
    validate=validate_wan,
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
