#!/usr/bin/env python3
"""Maintenance checks for this local TTS repository."""

import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterator

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(ROOT, ".agents", "skills")
SKILL_HEADINGS = ("## When to use", "## Steps", "## Checks")

REQUIRED = [
    "README.md",
    "AGENTS.md",
    "CHANGELOG.md",
    "LICENSE",
    "docs/spec.md",
    "docs/README.md",
    "docs/adr/README.md",
    "docs/adr/_template.md",
    "docs/design/README.md",
    "docs/design/principles.md",
    "docs/architecture/README.md",
    "docs/architecture/diagrams.md",
    "docs/quality/coding.md",
    "docs/quality/testing.md",
    "docs/quality/tdd-gate.md",
    "docs/quality/review.md",
    "docs/quality/security.md",
    "docs/quality/improvement.md",
    "docs/operations/runbook.md",
    "docs/operations/postmortem.md",
    "docs/operations/repository-setup.md",
    "docs/agents/ai-workflow.md",
    "scripts/check.py",
    "scripts/README.md",
    "scripts/tdd_gate.py",
    "scripts/tdd-gate.sh",
    "scripts/test_tdd_gate.py",
    "scripts/check-text.sh",
    "scripts/check-doc-drift.sh",
    "scripts/check_text.py",
    "specs/README.md",
    ".github/workflows/ci.yml",
    ".agents/README.md",
    "docs/agents/skill-evaluation.md",
    ".github/CODEOWNERS",
    ".github/labels.yml",
]

SKIP_DIRS = {
    ".git",
    ".tdd",
    ".venv",
    "venv",
    "models",
    "out",
    "dist",
    "build",
    "node_modules",
    ".ruff_cache",
    ".mypy_cache",
    ".pytest_cache",
}


def files() -> Iterator[tuple[str, str]]:
    for root, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in names:
            path = os.path.join(root, name)
            rel = os.path.relpath(path, ROOT)
            yield path, rel


def is_text(data: bytes) -> bool:
    return b"\x00" not in data


def check_format() -> int:
    problems = []
    for path, rel in files():
        data = open(path, "rb").read()
        if not is_text(data):
            continue
        if b"\r\n" in data or b"\r" in data:
            problems.append(f"{rel}: CRLF line ending")
        if data and not data.endswith(b"\n"):
            problems.append(f"{rel}: missing final newline")
        for i, line in enumerate(data.split(b"\n"), 1):
            if line.rstrip(b" \t") != line:
                problems.append(f"{rel}:{i}: trailing whitespace")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print("Format checks passed.")
    return 0


def check_links() -> int:
    missing = []
    link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    for path, rel in files():
        if not rel.endswith(".md"):
            continue
        text = open(path, encoding="utf-8").read()
        for match in link_re.finditer(text):
            target = match.group(1)
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target = target.split("#")[0]
            if not target:
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(path), target))
            if not os.path.exists(resolved):
                missing.append(f"{rel}: {target}")
    if missing:
        print("\n".join(missing), file=sys.stderr)
        return 1
    print("Link checks passed.")
    return 0


def check_layout() -> int:
    missing = [rel for rel in REQUIRED if not os.path.exists(os.path.join(ROOT, rel))]
    if missing:
        print("Missing required files:", file=sys.stderr)
        print("\n".join(missing), file=sys.stderr)
        return 1
    print("Layout checks passed.")
    return 0


def check_skills() -> int:
    problems = []
    catalog_path = os.path.join(ROOT, ".agents", "README.md")
    catalog = open(catalog_path, encoding="utf-8").read()
    names = sorted(name for name in os.listdir(SKILLS_DIR) if os.path.isdir(os.path.join(SKILLS_DIR, name)))
    if not names:
        problems.append(".agents/skills: no skills found")

    name_pattern = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
    for name in names:
        path = os.path.join(SKILLS_DIR, name, "SKILL.md")
        rel = os.path.relpath(path, ROOT)
        if not os.path.exists(path):
            problems.append(f"{rel}: missing SKILL.md")
            continue
        text = open(path, encoding="utf-8").read()
        fields = parse_frontmatter(text)
        declared = fields.get("name", "")
        description = fields.get("description", "")
        if declared != name:
            problems.append(f"{rel}: name {declared!r} must match directory {name!r}")
        if len(declared) > 64 or not name_pattern.match(declared):
            problems.append(f"{rel}: invalid skill name {declared!r}")
        if not description or len(description) > 1024:
            problems.append(f"{rel}: description must be 1-1024 characters")
        if "Use " not in description:
            problems.append(f"{rel}: description must state when to use the skill")
        for heading in SKILL_HEADINGS:
            if heading not in text:
                problems.append(f"{rel}: missing {heading!r} section")
        if f"`{name}`" not in catalog:
            problems.append(f"{rel}: skill missing from .agents/README.md catalog")

    for match in re.finditer(r"(?m)^\|[^|]*\|\s*`([a-z0-9-]+)`\s*\|", catalog):
        if match.group(1) not in names:
            problems.append(f".agents/README.md lists missing skill {match.group(1)!r}")

    for path, rel in files():
        if not rel.endswith(".md"):
            continue
        text = open(path, encoding="utf-8").read()
        for match in re.finditer(r"\.agents/skills/([a-z0-9-]+)/SKILL\.md", text):
            target = os.path.join(".agents", "skills", match.group(1), "SKILL.md")
            if not os.path.exists(os.path.join(ROOT, target)):
                problems.append(f"{rel}: missing skill path {target}")
        if not rel.startswith(".agents/skills/"):
            continue
        for match in re.finditer(r"`(scripts/[A-Za-z0-9_.-]+)", text):
            if not os.path.exists(os.path.join(ROOT, match.group(1))):
                problems.append(f"{rel}: missing command path {match.group(1)}")

    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print("Skill checks passed.")
    return 0


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}
    fields = {}
    for line in text[4:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return fields


def check_drift_selftest() -> int:
    with tempfile.TemporaryDirectory() as tmp:

        def run(*args: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(args, cwd=tmp, capture_output=True, text=True)

        run("git", "init", "-q")
        run("git", "config", "user.email", "test@example.invalid")
        run("git", "config", "user.name", "Test")
        open(os.path.join(tmp, "app.txt"), "w").write("one\n")
        run("git", "add", ".")
        run("git", "commit", "-qm", "code")
        open(os.path.join(tmp, "doc.md"), "w").write("doc\n")
        run("git", "add", ".")
        run("git", "commit", "-qm", "doc")
        open(os.path.join(tmp, "app.txt"), "a").write("two\n")
        run("git", "add", ".")
        run("git", "commit", "-qm", "code change")
        result = run("sh", os.path.join(ROOT, "scripts", "check-doc-drift.sh"), "app.txt", "doc.md")
        if result.returncode != 1 or "stale: code changed after doc" not in result.stdout:
            print("Drift selftest failed.", file=sys.stderr)
            print(result.stdout, result.stderr, file=sys.stderr)
            return 1
    print("Selftest passed.")
    return 0


def selftest() -> int:
    return check_layout() or check_links() or check_drift_selftest()


COMMANDS: dict[str, Callable[[], int]] = {
    "format": check_format,
    "links": check_links,
    "layout": check_layout,
    "skills": check_skills,
    "selftest": selftest,
}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        print("usage: repo_checks.py {format|links|layout|skills|selftest}", file=sys.stderr)
        sys.exit(2)
    sys.exit(COMMANDS[sys.argv[1]]())
