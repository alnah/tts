#!/usr/bin/env python3
"""Validate project configuration and GitHub workflows."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

from run_tool import run


def find_actionlint() -> str | None:
    found = shutil.which("actionlint")
    if found:
        return found
    fallback = Path.home() / "go" / "bin" / "actionlint"
    if fallback.is_file() and os.access(fallback, os.X_OK):
        return str(fallback)
    return None


def main() -> int:
    code = run(["validate-pyproject", "pyproject.toml"])
    if code != 0:
        return code
    actionlint = find_actionlint()
    if actionlint is None:
        print("missing tool: actionlint", file=sys.stderr)
        return 1
    return run([actionlint])


if __name__ == "__main__":
    raise SystemExit(main())
