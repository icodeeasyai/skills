#!/usr/bin/env python3
"""Create, edit or extend prompt-timed Gemini Omni Flash Preview videos."""

from __future__ import annotations

import argparse
from typing import Any

from _omni import add_video_modes, video_mode
from _video_common import StandardModelSpec, UserError, run_standard_model


def finish_payload(args: argparse.Namespace, payload: dict[str, Any]) -> None:
    mode = video_mode(args)
    if args.reference_video:
        if args.ratio is not None:
            raise UserError("Omit --ratio when using a source video with Omni Flash Preview.")
        payload.pop("ratio", None)
    if args.source_task_id:
        payload["source_task_id"] = args.source_task_id
    payload["generation_mode"] = mode


MODEL_SPEC = StandardModelSpec(
    canonical_id="gemini-omni-flash-preview",
    resolution_choices=("720p",),
    default_resolution="720p",
    ratio_choices=("16:9", "9:16"),
    default_ratio="16:9",
    duration_choices=(),
    default_duration=None,
    supports_audio=False,
    default_audio=None,
    supports_first_frame=False,
    supports_last_frame=False,
    max_reference_images=16,
    reference_image_role="reference_image",
    max_reference_videos=1,
    owned_assets=True,
    configure=add_video_modes,
    finish_payload=finish_payload,
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
