#!/usr/bin/env python3
"""Create or run a Vidu Q4 Preview video generation task."""

from __future__ import annotations

from _video_common import run_standard_model
from _vidu import vidu_spec


MODEL_SPEC = vidu_spec("viduq4-preview")


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
