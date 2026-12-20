"""Vidu video modes and constraints shared by the five model commands."""

from __future__ import annotations

import argparse
from typing import Any

from _video_common import StandardModelSpec, UserError, require_first_frame_for_last_frame


def _finish_vidu(args: argparse.Namespace, payload: dict[str, Any]) -> None:
    model = payload["model"]
    first = getattr(args, "first_frame", None)
    refs = getattr(args, "reference_image", [])
    require_first_frame_for_last_frame(args)
    if model in {"viduq3-pro", "viduq3-turbo"}:
        if refs:
            raise UserError("Use --first-frame and optionally --last-frame for this Vidu model.")
        limit = 2000
    elif model == "viduq4-preview":
        if bool(first) == bool(refs):
            raise UserError("Vidu Q4 needs either one --first-frame or 1–15 --reference-image inputs.")
        limit = 20000
    else:
        if not refs:
            raise UserError("Vidu Q3 and Q3 Mix require 1–7 --reference-image inputs.")
        limit = 5000

    prompt = payload.get("prompt", "")
    if len(prompt) > limit:
        raise UserError(f"Prompt exceeds {limit} characters for {model}.")
    if not prompt and not first:
        raise UserError("Vidu text and reference modes require --prompt or --prompt-file.")
    if first:
        if args.ratio is not None:
            raise UserError("Omit --ratio when the output follows the first frame.")
        payload.pop("ratio", None)


def vidu_spec(model: str) -> StandardModelSpec:
    q4 = model == "viduq4-preview"
    frames = model in {"viduq3-pro", "viduq3-turbo"}
    audio = q4 or frames
    resolutions: tuple[str, ...] = ("540p", "720p", "1080p")
    if q4:
        resolutions += ("2K", "4K")
    elif model == "viduq3-mix":
        resolutions = ("720p", "1080p")
    return StandardModelSpec(
        canonical_id=model,
        resolution_choices=resolutions,
        default_resolution="720p",
        ratio_choices=("1:1", "9:16", "16:9", "3:4", "4:3"),
        default_ratio="16:9",
        duration_choices=tuple(range(3 if q4 or model == "viduq3" else 1, 17)),
        default_duration=5,
        supports_audio=audio,
        default_audio=True if audio else None,
        supports_first_frame=q4 or frames,
        supports_last_frame=frames,
        max_reference_images=15 if q4 else 2 if frames else 7,
        reference_image_role="reference_image",
        owned_assets=True,
        optional_prompt=q4 or frames,
        finish_payload=_finish_vidu,
    )
