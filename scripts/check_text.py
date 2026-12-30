#!/usr/bin/env python3
"""Check Markdown files for forbidden typography and inflated prose patterns.

The rules follow the Skixx text contract: check tracked and non-ignored files,
report every finding, and ignore fenced code blocks.
"""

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

PROSE_RULES = {
    "stretched-vocabulary": re.compile(
        r"\b(?:bolster(?:s|ed|ing)?|crucial|deep dive|"
        r"delv(?:e|es|ed|ing)|enduring|enhanc(?:e|es|ed|ing)|"
        r"foster(?:s|ed|ing)?|garner(?:s|ed|ing)?|intricate|"
        r"meticulous|pivotal|seamlessly|showcas(?:e|es|ed|ing)|"
        r"tapestry|testament|underscor(?:e|es|ed|ing)|vibrant)\b",
        re.IGNORECASE,
    ),
    "importance-puffery": re.compile(
        r"\b(?:evolving landscape|indelible mark|deeply rooted|"
        r"key turning point|setting the stage for|"
        r"mark(?:s|ed|ing)? (?:a|the) (?:shift|turning point)|"
        r"reflect(?:s|ed|ing)? (?:a )?broader|"
        r"symboliz(?:e|es|ed|ing)|(?:stands?|serves?) as)\b",
        re.IGNORECASE,
    ),
    "superficial-analysis": re.compile(
        r"\b(?:aligns? with|"
        r"highlight(?:s|ed|ing)? (?:the )?importance|"
        r"resonat(?:e|es|ed|ing) with|valuable insights)\b",
        re.IGNORECASE,
    ),
    "promotional-language": re.compile(
        r"\b(?:boasts?|commitment to|diverse array|"
        r"exemplif(?:y|ies|ied|ying)|groundbreaking|in the heart of|"
        r"natural beauty|nestled|profound|renowned)\b",
        re.IGNORECASE,
    ),
    "rigid-conclusion": re.compile(
        r"\b(?:challenges and (?:future prospects|legacy)|future outlook|"
        r"in conclusion|in summary|"
        r"despite (?:its|these|those)[^.\n]{0,80}\bchallenges)\b",
        re.IGNORECASE,
    ),
    "vague-attribution": re.compile(
        r"\b(?:experts? (?:argue|say|note)|industry reports|"
        r"observers have cited|scholars? (?:argue|note)|"
        r"several sources (?:say|argue|claim|report)|"
        r"some critics argue)\b",
        re.IGNORECASE,
    ),
    "chat-artifact": re.compile(
        r"\b(?:as (?:a|an) (?:ai )?language model|"
        r"as of my last knowledge update|based on available information|"
        r"certainly|here is a|in the available sources|"
        r"in the provided sources|i hope this helps|is there anything else|"
        r"let me know|not widely (?:available|documented|disclosed)|"
        r"while specific details are limited|would you like|"
        r"you(?:'|\u2019)?re absolutely right)\b",
        re.IGNORECASE,
    ),
    "negative-parallelism": re.compile(
        r"\b(?:not (?:just|merely)\b[^.\n]{0,100}\bbut\b|not only\b)",
        re.IGNORECASE,
    ),
}


def markdown_files(target: Path) -> list[Path]:
    result = subprocess.run(
        ["git", "-C", str(target), "ls-files", "--cached", "--others", "--exclude-standard", "--", "*.md"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0:
        return sorted(target / line for line in result.stdout.splitlines() if line and (target / line).is_file())

    files: list[Path] = []
    for root, dirs, names in os.walk(target):
        dirs[:] = [name for name in dirs if name != ".git"]
        for name in names:
            if name.endswith(".md"):
                files.append(Path(root) / name)
    return sorted(files)


def fence_marker(line: str) -> tuple[str | None, int]:
    trimmed = line.lstrip(" \t")
    if len(trimmed) < 3 or trimmed[0] not in "`~":
        return None, 0
    marker = trimmed[0]
    count = 0
    while count < len(trimmed) and trimmed[count] == marker:
        count += 1
    if count < 3:
        return None, 0
    return marker, count


def fence_closes(line: str, marker: str, open_len: int) -> bool:
    trimmed = line.lstrip(" \t")
    count = 0
    while count < len(trimmed) and trimmed[count] == marker:
        count += 1
    return count >= open_len and trimmed[count:].strip() == ""


def find_prose_patterns(content: str) -> list[tuple[int, str, str]]:
    findings: list[tuple[int, str, str]] = []
    in_fence = False
    fence: str | None = None
    fence_len = 0
    for line_number, line in enumerate(content.split("\n"), 1):
        if in_fence:
            if fence is not None and fence_closes(line, fence, fence_len):
                in_fence = False
                fence = None
                fence_len = 0
            continue
        marker, length = fence_marker(line)
        if marker is not None:
            in_fence = True
            fence = marker
            fence_len = length
            continue
        for rule_name, pattern in PROSE_RULES.items():
            if pattern.search(line):
                findings.append((line_number, rule_name, line))
                break
    return findings


def report_findings(target: Path, files: list[Path]) -> bool:
    contents: dict[Path, str] = {}
    for path in files:
        try:
            contents[path] = path.read_text(encoding="utf-8", errors="ignore")
        except OSError as error:
            print(f"read {path}: {error}", file=sys.stderr)
            raise SystemExit(1) from error

    failed = False
    for label, symbol in FORBIDDEN.items():
        matches = [path.relative_to(target).as_posix() for path in files if symbol in contents[path]]
        if matches:
            failed = True
            print(f"{label} found in:", file=sys.stderr)
            print("\n".join(matches), file=sys.stderr)

    matches_by_rule: dict[str, list[str]] = {name: [] for name in PROSE_RULES}
    for path in files:
        relative = path.relative_to(target).as_posix()
        for line_number, rule_name, line in find_prose_patterns(contents[path]):
            matches_by_rule[rule_name].append(f"{relative}:{line_number}:{line}")

    for rule_name in PROSE_RULES:
        matches = matches_by_rule[rule_name]
        if matches:
            failed = True
            print(f"Prose pattern found ({rule_name}):", file=sys.stderr)
            print("\n".join(matches), file=sys.stderr)
    return failed


def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    if not target.exists():
        print(f"missing target: {target}", file=sys.stderr)
        return 1
    files = markdown_files(target)
    if report_findings(target, files):
        return 1
    print("Text checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
