#!/usr/bin/env python3
"""Create or run a FLUX 3 Video task, including drafts and enhancement."""

from __future__ import annotations

from _video_common import (
    StandardModelSpec,
    UserError,
    require_first_frame_for_last_frame,
    run_standard_model,
)


def configure(command):
    command.add_argument("--draft", action="store_true", help="Create an HD draft.")
    command.add_argument("--source-task-id", help="Enhance an owned, completed draft.")
    command.set_defaults(duration=None, generate_audio=None)


def finish_payload(args, payload):
    if args.source_task_id is not None:
        task_id = args.source_task_id.strip()
        if not task_id or any(c.isspace() for c in task_id):
            raise UserError("--source-task-id must be a non-empty task ID.")
        if (args.prompt is not None or args.prompt_file is not None or payload.get("content")
                or args.duration is not None or args.generate_audio is not None
                or args.ratio or args.draft):
            raise UserError("Draft enhancement accepts only --source-task-id and --resolution.")
        for key in ("prompt", "duration", "ratio", "generate_audio"):
            payload.pop(key, None)
        payload["generation_mode"] = "draft_enhance"
        payload["source_task_id"] = task_id
        return
    if not payload.get("prompt"):
        raise UserError("FLUX 3 Video requires a prompt unless enhancing a draft.")
    if args.draft:
        if args.resolution != "hd":
            raise UserError("Draft generation requires --resolution hd.")
        payload["draft"] = True
    require_first_frame_for_last_frame(args)
    if len(args.reference_image) + bool(args.first_frame) + bool(args.last_frame) > 10:
        raise UserError("FLUX 3 Video accepts at most 10 images including frames.")
    if args.last_frame:
        # Keep the order first, middle (including repeats), last, video.
        order = {"first_frame": 0, "reference_image": 1, "last_frame": 2, "reference_video": 3}
        payload["content"].sort(key=lambda item: order[item["role"]])
    payload["duration"] = args.duration or MODEL_SPEC.default_duration
    payload["generate_audio"] = True if args.generate_audio is None else args.generate_audio


MODEL_SPEC = StandardModelSpec(
    canonical_id="flux-3-video",
    resolution_choices=("hd", "fhd"),
    default_resolution="hd",
    ratio_choices=("auto", "21:9", "2:1", "16:9", "4:3", "1:1", "3:4", "9:16"),
    default_ratio="auto",
    duration_choices=tuple(range(5, 21)),
    default_duration=5,
    supports_audio=True,
    default_audio=True,
    supports_first_frame=True,
    supports_last_frame=True,
    max_reference_images=10,
    reference_image_role="reference_image",
    max_reference_videos=1,
    owned_assets=True,
    optional_prompt=True,
    configure=configure,
    finish_payload=finish_payload,
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
