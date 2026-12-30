#!/usr/bin/env python3
"""Report dead code with vulture."""

from __future__ import annotations

from run_tool import run


def main() -> int:
    return run(["vulture", "audiobook.py", "tests"])


if __name__ == "__main__":
    raise SystemExit(main())
