#!/usr/bin/env python3
"""Create or run a HappyWan Prime video task."""

from __future__ import annotations

from dataclasses import replace

from _video_common import run_standard_model
from happywan import MODEL_SPEC as HAPPYWAN_SPEC


MODEL_SPEC = replace(
    HAPPYWAN_SPEC,
    canonical_id="happywan-prime",
    resolution_choices=(*HAPPYWAN_SPEC.resolution_choices, "4k", "4k-hdr"),
)


def main(argv: list[str] | None = None) -> int:
    return run_standard_model(MODEL_SPEC, argv)


if __name__ == "__main__":
    raise SystemExit(main())
