#!/usr/bin/env python3
"""Replace the old generation command when updating an existing installation."""

from __future__ import annotations

import sys

from _video_common import emit_result


def report_retirement(model: str, argv: list[str] | None) -> int:
    message = (
        f"{model} is retired. No task was submitted. For an existing task, use "
        "video_task.py poll TASK_ID or video_task.py download TASK_ID --output video.mp4."
    )
    error = {"code": "model_retired", "stage": "submission", "message": message}
    args = sys.argv[1:] if argv is None else argv
    emit_result({"error": error, "summary": message}, json_mode="--json" in args)
    return 1


def main(argv: list[str] | None = None) -> int:
    return report_retirement("Kling 2.6", argv)


if __name__ == "__main__":
    raise SystemExit(main())
