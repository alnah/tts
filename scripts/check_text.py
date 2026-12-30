#!/usr/bin/env python3
"""Check Markdown files for forbidden typography and common AI-writing patterns."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

FORBIDDEN = {
    "curly apostrophe": "\u2019",
    "single-character ellipsis": "\u2026",
    "em dash": "\u2014",
}
PATTERN_RE = re.compile(
    r"crucial|pivotal|seamlessly|delv(e|ing)|tapestry|testament|underscor(e|ing)|"
    r"showcas(e|ing)|foster(ing)?|enhanc(e|ing)|vibrant|intricate|meticulous|"
    r"not only|in conclusion|in summary|serves as|stands as",
    re.IGNORECASE,
)
SKIP_DIRS = {".git", ".venv", "venv", "models", "out", "node_modules"}


def markdown_files(target: Path) -> list[Path]:
    result = subprocess.run(
        ["git", "-C", str(target), "ls-files", "--cached", "--others", "--exclude-standard", "--", "*.md"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0:
        git_files = [target / line for line in result.stdout.splitlines() if line]
        return [path for path in git_files if path.is_file()]
    files: list[Path] = []
    for root, dirs, names in os.walk(target):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in names:
            if name.endswith(".md"):
                files.append(Path(root) / name)
    return sorted(files)


def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    failed = False
    files = markdown_files(target)
    for label, char in FORBIDDEN.items():
        hits = []
        for path in files:
            text = path.read_text(encoding="utf-8", errors="ignore")
            if char in text:
                hits.append(path.relative_to(target).as_posix())
        if hits:
            print(f"{label} found in:", file=sys.stderr)
            for hit in hits:
                print(f"./{hit}", file=sys.stderr)
            failed = True

    pattern_hits: list[str] = []
    for path in files:
        rel = path.relative_to(target).as_posix()
        if rel == "scripts/check-text.sh":
            continue
        for line_number, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if PATTERN_RE.search(line):
                pattern_hits.append(f"./{rel}:{line_number}:{line}")
    if pattern_hits:
        print("AI-writing pattern found:", file=sys.stderr)
        print("\n".join(pattern_hits), file=sys.stderr)
        failed = True

    if failed:
        return 1
    print("Text checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
