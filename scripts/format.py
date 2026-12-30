#!/usr/bin/env python3
"""Format Python sources with ruff."""

from __future__ import annotations

import sys

from run_tool import run


def main(argv: list[str]) -> int:
    command = ["ruff", "format"]
    if "--check" in argv:
        command.append("--check")
    command.append(".")
    return run(command)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
