#!/usr/bin/env python3
"""Run the fast test suite with branch coverage."""

from __future__ import annotations

import sys

from run_tool import run


def main() -> int:
    return run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--cov",
            "--cov-report=term-missing",
            "-m",
            "not slow and not model and not eval",
        ]
    )


if __name__ == "__main__":
    raise SystemExit(main())
