"""Validation and payload rules for Kling 4 and Kling 4.0 Flash."""

from __future__ import annotations

from _video_common import StandardModelSpec, UserError, require_first_frame_for_last_frame


def configure(command):
    command.add_argument("--mode", choices=("auto", "reference", "edit", "extend"), default="auto")
    # Editing defaults to the source video's measured length instead of 5s.
    command.set_defaults(duration=None)


def finish_payload(args, payload):
    mode = args.mode
    videos = args.reference_video
    images = args.reference_image
    last = getattr(args, "last_frame", None)
    flash = payload["model"] == "kling-v4-flash"
    if mode == "auto":
        mode = "reference" if videos or images else "standard"
    if mode != "standard":
        payload["omni_reference_task_type"] = mode
    if mode != "standard" or not args.first_frame:
        if not payload.get("prompt"):
            raise UserError("Kling 4 needs a prompt unless generating from frames.")
    if mode in ("edit", "extend") and len(videos) != 1:
        raise UserError("--mode edit and extend require exactly one --reference-video.")
    if mode == "reference" and not (videos or images):
        raise UserError("--mode reference needs --reference-video or --reference-image.")
    if mode in ("reference", "edit") and (args.first_frame or last):
        raise UserError("Use --reference-image instead of frames for reference or edit mode.")
    if mode == "extend":
        if args.first_frame or images:
            raise UserError("Extension accepts no first frame or reference images.")
    else:
        require_first_frame_for_last_frame(args)
    if args.ratio == "auto" and mode != "reference":
        raise UserError("--ratio auto is only supported for reference generation.")
    if args.ratio and (mode == "extend" or (flash and args.first_frame)):
        raise UserError("Omit --ratio for extension and Flash first-frame generation.")
    if not args.ratio and (mode != "standard" or args.first_frame):
        payload.pop("ratio", None)
    if args.duration is None:
        if mode == "edit":
            payload.pop("duration", None)
        else:
            payload["duration"] = 5


def kling_spec(*, flash: bool) -> StandardModelSpec:
    return StandardModelSpec(
        canonical_id="kling-v4-flash" if flash else "kling-v4",
        resolution_choices=("720p",) if flash else ("720p", "1080p"),
        default_resolution="720p",
        ratio_choices=("16:9", "9:16", "1:1", "21:9", "auto"),
        default_ratio="16:9",
        duration_choices=tuple(range(3, 21 if flash else 31)),
        default_duration=5,
        supports_audio=False,
        default_audio=None,
        supports_first_frame=True,
        supports_last_frame=not flash,
        max_reference_images=10 if flash else 8,
        reference_image_role="reference_image",
        max_reference_videos=5,
        owned_assets=True,
        optional_prompt=True,
        configure=configure,
        finish_payload=finish_payload,
    )
