#!/usr/bin/env python3
"""Static, read-only audit of a repository against project-keel contracts."""
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def exists_any(base, paths):
    for rel in paths:
        if os.path.exists(os.path.join(base, rel)):
            return rel
    return None

def find_files(base, patterns):
    hits = []
    for root, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", ".venv", "venv", "dist", "build", "target")]
        for name in names:
            rel = os.path.relpath(os.path.join(root, name), base)
            for pat in patterns:
                if re.search(pat, rel):
                    hits.append(rel)
                    break
    return sorted(hits)

def read(path):
    try:
        return open(path, encoding="utf-8", errors="ignore").read()
    except OSError:
        return ""

def check_links(base):
    missing = []
    link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    for root, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", ".venv", "venv")]
        for name in names:
            if not name.endswith(".md"):
                continue
            path = os.path.join(root, name)
            rel = os.path.relpath(path, base)
            text = read(path)
            for m in link_re.finditer(text):
                target = m.group(1)
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                target = target.split("#")[0]
                if not target:
                    continue
                resolved = os.path.normpath(os.path.join(os.path.dirname(path), target))
                if not os.path.exists(resolved):
                    missing.append((rel, target))
    return missing

def audit(target):
    rows = []
    def add(area, check, found, evidence, status=None):
        if status is None:
            status = "present" if found else "absent"
        rows.append((area, check, status, evidence))

    # Phase 1: framing
    spec = exists_any(target, ["docs/spec.md", "SPEC.md", "docs/brief.md"])
    add("1 Cadrage", "Problem brief / spec", bool(spec), spec or "none")
    adr_files = find_files(target, [r"(^|/)docs/(adr|decisions)/.*\.md$", r"(^|/)ADR-.*\.md$", r"(^|/)adr-.*\.md$"])
    adr_files = [f for f in adr_files if not f.endswith("README.md") and "_TEMPLATE" not in f and "template" not in f.lower()]
    add("1 Cadrage", "Decision records", bool(adr_files), f"{len(adr_files)} file(s)" if adr_files else "none")
    design = exists_any(target, ["docs/design/README.md", "docs/design/principles.md", "docs/design"])
    arch = exists_any(target, ["docs/architecture/README.md", "docs/architecture/diagrams.md", "docs/architecture"])
    add("1 Cadrage", "Design and architecture docs", bool(design or arch), ", ".join(x for x in [design, arch] if x) or "none")

    # Phase 2: foundations
    agents = exists_any(target, ["AGENTS.md", "CLAUDE.md", ".agents/README.md"])
    add("2 Fondations", "Agent instructions", bool(agents), agents or "none")
    editor = exists_any(target, [".editorconfig"])
    add("2 Fondations", "Editor baseline", bool(editor), editor or "none")
    fmt = exists_any(target, [".prettierrc", ".prettierrc.json", ".prettierrc.js", "biome.json", "ruff.toml", "pyproject.toml", ".go.mod", "go.mod", "rustfmt.toml", ".clang-format"])
    add("2 Fondations", "Formatter or project manifest", bool(fmt), fmt or "none")
    ci = find_files(target, [r"^(\.github/workflows/.*\.ya?ml|\.gitlab-ci\.ya?ml|\.circleci/config\.yml)$"])
    add("2 Fondations", "CI workflow", bool(ci), ", ".join(ci[:4]) if ci else "none")
    lock = exists_any(target, ["go.sum", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "uv.lock", "poetry.lock", "Cargo.lock", "composer.lock", "Gemfile.lock"])
    add("2 Fondations", "Dependency lock file", bool(lock), lock or "none")
    runner = exists_any(target, ["justfile", "Makefile", "Taskfile.yml", "bin/check", "package.json"])
    add("2 Fondations", "Single command entry", bool(runner), runner or "none")

    # Phase 3: design rules
    principles = exists_any(target, ["docs/design/principles.md", "docs/architecture/principles.md", "docs/architecture/README.md"])
    add("3 Conception", "Design rules documented", bool(principles), principles or "none")
    diagrams = find_files(target, [r"\.mmd$", r"docs/architecture/.*\.md$"])
    add("3 Conception", "Diagram artifacts", bool(diagrams), f"{len(diagrams)} file(s)" if diagrams else "none")
    strict = False
    evidence = []
    for name in ["tsconfig.json", "pyproject.toml", "mypy.ini", "pyrightconfig.json"]:
        path = os.path.join(target, name)
        if os.path.exists(path):
            content = read(path)
            if "strict" in content or "mypy" in content or "pyright" in content or "typeChecking" in content:
                strict = True
                evidence.append(name)
    add("3 Conception", "Static type configuration", strict, ", ".join(evidence) if evidence else "not detected")

    # Phase 4: coding and review
    coding = exists_any(target, ["docs/quality/coding.md", "CONTRIBUTING.md"])
    add("4 Implémentation", "Coding or contribution guide", bool(coding), coding or "none")
    pr_template = find_files(target, [r"(^|/)\.github/(pull_request_template\.md|PULL_REQUEST_TEMPLATE/.*\.md)$"])
    add("4 Implémentation", "Pull request template", bool(pr_template), ", ".join(pr_template[:3]) if pr_template else "none")
    review_doc = exists_any(target, ["docs/quality/review.md"])
    add("4 Implémentation", "Review rules", bool(review_doc), review_doc or "none")

    # Phase 5: verification and security
    tests = find_files(target, [r"(^|/)(tests?|spec|__tests__)/", r"(^|/)test_.*\.py$", r"(^|/).*_test\.go$", r"(^|/).*\.(test|spec)\.(js|ts|jsx|tsx)$", r"(^|/)tests?\.rs$"])
    add("5 Vérification", "Test files", bool(tests), f"{len(tests)} file(s)" if tests else "none")
    quality_doc = exists_any(target, ["docs/quality/testing.md"])
    add("5 Vérification", "Testing rules", bool(quality_doc), quality_doc or "none")
    security = exists_any(target, ["SECURITY.md", "docs/quality/security.md", ".env.example"])
    add("5 Vérification", "Security policy or env template", bool(security), security or "none")
    depbot = exists_any(target, [".github/dependabot.yml", ".github/dependabot.yaml", "renovate.json", "renovate.json5", ".github/renovate.json"])
    add("5 Vérification", "Dependency update config", bool(depbot), depbot or "none")

    # Phase 6: delivery and operations
    changelog = exists_any(target, ["CHANGELOG.md", "CHANGES.md", "HISTORY.md"])
    add("6 Livraison", "Changelog", bool(changelog), changelog or "none")
    tags = subprocess.run(["git", "-C", target, "tag"], capture_output=True, text=True).stdout.split() if os.path.isdir(os.path.join(target, ".git")) else []
    add("6 Livraison", "Release tags", bool(tags), f"{len(tags)} tag(s)" if tags else "none")
    runbook = exists_any(target, ["docs/operations/runbook.md", "runbook.md", "docs/operations/postmortem.md"])
    add("6 Livraison", "Operations guide", bool(runbook), runbook or "none")

    # Text and links checks
    text_result = subprocess.run(["sh", os.path.join(ROOT, "scripts", "check-text.sh"), target], capture_output=True, text=True)
    text_ok = text_result.returncode == 0
    missing_links = check_links(target)

    commit = "not a git repository"
    git_dir = os.path.join(target, ".git")
    if os.path.isdir(git_dir):
        commit = subprocess.run(["git", "-C", target, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip() or "unknown"

    lines = []
    lines.append(f"# Repository audit: {os.path.basename(os.path.abspath(target))}")
    lines.append("")
    lines.append(f"- Path: `{os.path.abspath(target)}`")
    lines.append(f"- Commit: `{commit}`")
    lines.append(f"- Date: {datetime.now(timezone.utc).strftime('%Y-%m-%d')}")
    lines.append("- Mode: static, read-only; target scripts were not executed.")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("| Phase | Status |")
    lines.append("| --- | --- |")
    phases = {}
    for area, check, status, evidence in rows:
        phases.setdefault(area, []).append(status)
    for area, statuses in phases.items():
        if all(s == "present" for s in statuses):
            label = "present"
        elif any(s == "present" for s in statuses):
            label = "partial"
        else:
            label = "absent"
        lines.append(f"| {area} | {label} |")
    lines.append("")
    lines.append("## Evidence")
    lines.append("")
    lines.append("| Area | Check | Status | Evidence |")
    lines.append("| --- | --- | --- | --- |")
    for area, check, status, evidence in rows:
        lines.append(f"| {area} | {check} | {status} | `{evidence}` |")
    lines.append("")
    lines.append("## Text and links")
    lines.append("")
    lines.append(f"- Text check: `{'pass' if text_ok else 'fail'}`")
    lines.append(f"- Missing relative links: `{len(missing_links)}`")
    for rel, target_link in missing_links[:20]:
        lines.append(f"  - `{rel}` -> `{target_link}`")
    lines.append("")
    lines.append("## Manual checks")
    lines.append("")
    lines.append("- Run the project's own gates inside an isolated container or VM.")
    lines.append("- Read the CI workflows before you run any command from the target repository.")
    lines.append("- Review pull requests for evidence: command, output, risk, rollback.")
    lines.append("- Check branch protection, labels, and security settings on the hosting platform.")
    lines.append("- Confirm whether AI-assisted changes have tests and human review.")
    lines.append("")
    return "\n".join(lines)

if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        print("usage: audit-repo.sh <path> [output.md]", file=sys.stderr)
        sys.exit(2)
    target = sys.argv[1]
    if not os.path.isdir(target):
        print(f"not a directory: {target}", file=sys.stderr)
        sys.exit(2)
    report = audit(target)
    if len(sys.argv) == 3:
        open(sys.argv[2], "w", encoding="utf-8").write(report)
        print(f"wrote {sys.argv[2]}")
    else:
        print(report)
