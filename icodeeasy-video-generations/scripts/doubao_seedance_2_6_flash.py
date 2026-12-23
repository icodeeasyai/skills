#!/usr/bin/env python3
"""Create or run a Seedance 2.6 Flash video task."""

from __future__ import annotations

from dataclasses import replace

from _video_common import run_standard_model
from doubao_seedance_2_6 import MODEL_SPEC as SEEDANCE_26_SPEC


MODEL_SPEC = replace(
    SEEDANCE_26_SPEC,
    canonical_id="doubao-seedance-2-6-flash",
    resolution_choices=("480p", "720p", "1080p"),
    max_reference_videos=5,
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
