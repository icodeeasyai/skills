#!/usr/bin/env python3
"""Create or run an eight-second Veo 3.1 Fast video task."""

from __future__ import annotations

from _omni import validate_frames
from _video_common import StandardModelSpec, run_standard_model

MODEL_SPEC = StandardModelSpec(
    canonical_id="veo3.1-fast",
    resolution_choices=("720p", "1080p", "4K"),
    default_resolution="720p",
    ratio_choices=("16:9", "9:16"),
    default_ratio="16:9",
    duration_choices=(8,),
    default_duration=8,
    supports_audio=False,
    default_audio=None,
    supports_first_frame=True,
    supports_last_frame=True,
    max_reference_images=3,
    reference_image_role="reference_image",
    owned_assets=True,
    validate=validate_frames,
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
