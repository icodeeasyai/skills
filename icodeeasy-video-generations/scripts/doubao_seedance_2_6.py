#!/usr/bin/env python3
"""Create or run a Seedance 2.6 video task."""

from __future__ import annotations

from _video_common import (
    StandardModelSpec,
    UserError,
    require_first_frame_for_last_frame,
    run_standard_model,
)


def validate_frames(args):
    require_first_frame_for_last_frame(args)
    if args.first_frame:
        if args.reference_image or args.reference_video:
            raise UserError("Seedance 2.6 frames cannot be mixed with reference images or videos.")
        if args.ratio not in (None, "adaptive"):
            raise UserError("Seedance 2.6 follows the first frame. Omit --ratio or use adaptive.")


MODEL_SPEC = StandardModelSpec(
    canonical_id="doubao-seedance-2-6",
    resolution_choices=("720p", "1080p", "4K"),
    default_resolution="720p",
    ratio_choices=("16:9", "4:3", "1:1", "3:4", "9:16", "21:9", "adaptive"),
    default_ratio="9:16",
    duration_choices=tuple(range(4, 31)),
    default_duration=4,
    supports_audio=True,
    default_audio=True,
    always_generates_audio=True,
    supports_first_frame=True,
    supports_last_frame=True,
    max_reference_images=2,
    reference_image_role="reference_image",
    max_reference_videos=10,
    validate=validate_frames,
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
