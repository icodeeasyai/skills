#!/usr/bin/env python3
"""Create or run a HappyWan video task."""

from __future__ import annotations

import argparse
from typing import Any

from _video_common import StandardModelSpec, UserError, run_standard_model


def finish_happywan(args: argparse.Namespace, payload: dict[str, Any]) -> None:
    if args.reference_image and (args.first_frame or args.last_frame):
        raise UserError("HappyWan cannot mix reference images with frames.")
    prompt = payload.get("prompt", "")
    if not prompt and not payload.get("content"):
        raise UserError("HappyWan requires a prompt or image input.")
    if len(prompt) > 20000:
        raise UserError("HappyWan prompts must not exceed 20000 characters.")


MODEL_SPEC = StandardModelSpec(
    canonical_id="happywan",
    resolution_choices=("480p", "720p", "1080p"),
    default_resolution="1080p",
    ratio_choices=("adaptive", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16"),
    default_ratio="adaptive",
    duration_choices=tuple(range(2, 46)),
    default_duration=5,
    supports_audio=True,
    default_audio=True,
    supports_first_frame=True,
    supports_last_frame=True,
    max_reference_images=50,
    reference_image_role="reference_image",
    owned_assets=True,
    optional_prompt=True,
    finish_payload=finish_happywan,
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
