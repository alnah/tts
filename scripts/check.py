#!/usr/bin/env python3
"""Run every project gate in order."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATES = ("format", "lint", "deadcode", "typecheck", "test", "build")


def is_executable(path: Path) -> bool:
    return path.is_file() and os.access(path, os.X_OK)


def run_gate(gate: str) -> int:
    script = ROOT / "scripts" / f"{gate}.py"
    if not is_executable(script):
        print(f"missing gate: scripts/{gate}.py", file=sys.stderr)
        return 127
    print(f"==> {gate}")
    command = [str(script)]
    if gate == "format":
        command.append("--check")
    return subprocess.run(command, check=False).returncode


def doc_drift_pairs() -> list[str]:
    pairs_file = ROOT / "scripts" / "doc-drift-pairs.txt"
    env_pairs = os.environ.get("DOC_DRIFT_PAIRS", "").split()
    if env_pairs:
        return env_pairs
    if not pairs_file.is_file():
        return []
    pairs: list[str] = []
    for line in pairs_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        pairs.extend(line.split())
    return pairs


def main() -> int:
    os.chdir(ROOT)
    missing = False
    for gate in GATES:
        code = run_gate(gate)
        if code == 127:
            missing = True
            continue
        if code != 0:
            return code

    text_script = ROOT / "scripts" / "check-text.sh"
    if is_executable(text_script):
        print("==> text")
        code = subprocess.run([str(text_script)], check=False).returncode
        if code != 0:
            return code

    drift_script = ROOT / "scripts" / "check-doc-drift.sh"
    pairs = doc_drift_pairs()
    if is_executable(drift_script) and pairs:
        print("==> documentation drift")
        code = subprocess.run([str(drift_script), *pairs], check=False).returncode
        if code != 0:
            return code

    repo_checks = ROOT / "scripts" / "repo_checks.py"
    if repo_checks.is_file():
        print("==> repository checks")
        for check in ("links", "skills", "layout", "selftest"):
            code = subprocess.run([sys.executable, str(repo_checks), check], check=False).returncode
            if code != 0:
                return code

    config = ROOT / "scripts" / "config.py"
    if is_executable(config):
        print("==> config")
        code = subprocess.run([str(config)], check=False).returncode
        if code != 0:
            return code

    if missing:
        print("One or more project gates are missing.", file=sys.stderr)
        return 1
    print("All gates passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
