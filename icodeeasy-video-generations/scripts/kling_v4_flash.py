#!/usr/bin/env python3
"""Create or run a Kling 4.0 Flash video generation task."""

from __future__ import annotations

from _kling4 import kling_spec
from _video_common import run_standard_model


MODEL_SPEC = kling_spec(flash=True)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
