#!/usr/bin/env python3
"""Create or run a Kling 4.5 Preview video task."""

from __future__ import annotations

from _video_common import (
    StandardModelSpec,
    UserError,
    require_first_frame_for_last_frame,
    run_standard_model,
)


def finish_payload(args, payload):
    if args.first_frame:
        if args.ratio:
            raise UserError("Kling 4.5 Preview follows the first frame. Omit --ratio.")
        payload.pop("ratio", None)


MODEL_SPEC = StandardModelSpec(
    canonical_id="kling-v4.5-preview",
    resolution_choices=("480p", "1080p"),
    default_resolution="1080p",
    ratio_choices=("16:9", "9:16", "1:1", "21:9", "4:3", "3:4"),
    default_ratio="16:9",
    duration_choices=tuple(range(3, 46)),
    default_duration=5,
    supports_audio=False,
    default_audio=None,
    supports_first_frame=True,
    supports_last_frame=True,
    max_reference_images=0,
    owned_assets=True,
    validate=require_first_frame_for_last_frame,
    finish_payload=finish_payload,
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
