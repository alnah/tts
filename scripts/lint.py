#!/usr/bin/env python3
"""Lint Python sources with ruff."""

from __future__ import annotations

from run_tool import run


def main() -> int:
    return run(["ruff", "check", "."])


if __name__ == "__main__":
    raise SystemExit(main())
