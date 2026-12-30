#!/usr/bin/env python3
"""Build source and wheel distributions."""

from __future__ import annotations

import sys

from run_tool import run


def main() -> int:
    return run([sys.executable, "-m", "build"])


if __name__ == "__main__":
    raise SystemExit(main())
