#!/usr/bin/env python3
"""Report when a document changed before the code it describes."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=False)


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 2:
        print("usage: check_doc_drift.py <code_path> <doc_path> [<code_path> <doc_path> ...]", file=sys.stderr)
        return 2
    status = 0
    for index in range(0, len(args) - 1, 2):
        code_path = args[index]
        doc_path = args[index + 1]
        code_rev = git("log", "-1", "--format=%H", "--", code_path).stdout.strip()
        doc_rev = git("log", "-1", "--format=%H", "--", doc_path).stdout.strip()
        shallow_path = git("rev-parse", "--git-path", "shallow").stdout.strip()
        if not code_rev or not doc_rev:
            print(f"can't tell: no commit touches {code_path} or {doc_path}")
            continue
        shallow = Path(shallow_path)
        if shallow.is_file() and (
            code_rev in shallow.read_text(encoding="utf-8").split()
            or doc_rev in shallow.read_text(encoding="utf-8").split()
        ):
            print(f"can't tell: shallow history for {code_path} or {doc_path}")
            continue
        if code_rev == doc_rev:
            print(f"current: changed together: {doc_path}")
        elif git("merge-base", "--is-ancestor", doc_rev, code_rev).returncode == 0:
            print(f"stale: code changed after doc: {code_path} -> {doc_path}")
            status = 1
        elif git("merge-base", "--is-ancestor", code_rev, doc_rev).returncode == 0:
            print(f"current: doc changed after code: {doc_path}")
        else:
            print(f"can't tell: unrelated history for {code_path} and {doc_path}")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
