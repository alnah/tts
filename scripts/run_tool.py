"""Subprocess helper for repository task scripts."""

from __future__ import annotations

import subprocess
import sys


def run(command: list[str]) -> int:
    """Run a command and return its exit code."""
    try:
        completed = subprocess.run(command, check=False)
    except FileNotFoundError:
        print(f"missing tool: {command[0]}", file=sys.stderr)
        return 1
    return completed.returncode
