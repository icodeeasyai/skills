"""Input rules shared by the Google video model commands."""

from __future__ import annotations

import argparse

from _video_common import UserError, require_first_frame_for_last_frame


def validate_frames(args: argparse.Namespace) -> None:
    require_first_frame_for_last_frame(args)
    if args.first_frame and args.reference_image:
        raise UserError("Use frames or reference images, not both.")


def add_video_modes(command: argparse.ArgumentParser) -> None:
    command.add_argument("--source-task-id", help="Completed iCodeEasy task from this model to extend")
    command.add_argument(
        "--generation-mode", choices=("auto", "edit", "extend"), default="auto",
        help="A video asset defaults to edit. Choose extend to append new footage.",
    )


def video_mode(args: argparse.Namespace) -> str:
    """Determine the requested task and reject ambiguous media combinations."""
    if args.source_task_id is not None:
        if not args.source_task_id or any(c.isspace() for c in args.source_task_id):
            raise UserError("--source-task-id requires the task ID returned by the iCodeEasy video API.")
        if args.reference_video or args.reference_image or getattr(args, "first_frame", None):
            raise UserError("--source-task-id cannot be used with uploaded media.")
        if args.generation_mode == "edit":
            raise UserError("Editing requires an uploaded --reference-video.")
        return "extend"
    if args.reference_video:
        if args.reference_image or getattr(args, "first_frame", None):
            raise UserError("Use a source video or images separately.")
        return "extend" if args.generation_mode == "extend" else "edit"
    if args.generation_mode != "auto":
        raise UserError("Editing or extension requires a video source.")
    return "reference" if args.reference_image else "auto"
