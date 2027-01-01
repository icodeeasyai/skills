#!/usr/bin/env python3
"""Replace the old Kling Video O1 command when updating an existing installation."""

from __future__ import annotations

from kling_v2_6 import report_retirement


def main(argv: list[str] | None = None) -> int:
    return report_retirement("Kling Video O1", argv)


if __name__ == "__main__":
    raise SystemExit(main())
