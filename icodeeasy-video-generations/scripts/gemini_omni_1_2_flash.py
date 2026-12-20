#!/usr/bin/env python3
"""Create, edit or extend videos with Gemini Omni 1.2 Flash."""

from __future__ import annotations

import argparse
from typing import Any

from _omni import add_video_modes, validate_frames, video_mode
from _video_common import StandardModelSpec, UserError, run_standard_model


def configure(command: argparse.ArgumentParser) -> None:
    add_video_modes(command)
    # Duration must be absent for edits, even when a default normally applies.
    command.set_defaults(duration=None)


def finish_payload(args: argparse.Namespace, payload: dict[str, Any]) -> None:
    mode = video_mode(args)
    if mode == "edit":
        if args.duration is not None:
            raise UserError("Editing follows the video's length. Omit --duration.")
        payload.pop("duration", None)
    else:
        payload["duration"] = args.duration or MODEL_SPEC.default_duration
        if (args.last_frame or mode == "extend") and payload["duration"] > 10:
            raise UserError("Interpolation or extension is limited to 3–10 seconds.")
    if args.source_task_id:
        payload["source_task_id"] = args.source_task_id
    payload["generation_mode"] = mode


MODEL_SPEC = StandardModelSpec(
    canonical_id="gemini-omni-1.2-flash",
    resolution_choices=("360p", "720p", "1080p", "4k"),
    default_resolution="720p",
    ratio_choices=("16:9", "9:16"),
    default_ratio="16:9",
    duration_choices=tuple(range(3, 16)),
    default_duration=10,
    supports_audio=False,
    default_audio=None,
    supports_first_frame=True,
    supports_last_frame=True,
    max_reference_images=10,
    reference_image_role="reference_image",
    max_reference_videos=1,
    owned_assets=True,
    validate=validate_frames,
    configure=configure,
    finish_payload=finish_payload,
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
