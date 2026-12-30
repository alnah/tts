#!/usr/bin/env python3
"""Check static types with mypy."""

from __future__ import annotations

from run_tool import run


def main() -> int:
    return run(["mypy"])


if __name__ == "__main__":
    raise SystemExit(main())
