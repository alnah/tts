#!/usr/bin/env python3
"""Deterministic TDD phase gate for a single implementation session."""

import argparse
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Any, NoReturn, cast

STATE_DIR = ".tdd"
STATE_FILE = os.path.join(STATE_DIR, "state.json")
EVIDENCE_DIR = os.path.join(STATE_DIR, "evidence")
IGNORED_DIRS = {".git", ".tdd", "node_modules", ".venv", "venv", "dist", "build", "target"}


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], capture_output=True, text=True)


def root() -> str:
    r = git("rev-parse", "--show-toplevel")
    if r.returncode != 0:
        print("not a git repository", file=sys.stderr)
        sys.exit(2)
    return r.stdout.strip()


def load_state(base: str) -> dict[str, Any]:
    path = os.path.join(base, STATE_FILE)
    if not os.path.exists(path):
        print("no TDD session. Run start first.", file=sys.stderr)
        sys.exit(2)
    return cast(dict[str, Any], json.load(open(path, encoding="utf-8")))


def save_state(base: str, state: dict[str, Any]) -> None:
    os.makedirs(os.path.join(base, STATE_DIR), exist_ok=True)
    state["updated"] = datetime.now(UTC).isoformat()
    with open(os.path.join(base, STATE_FILE), "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, sort_keys=True)
        f.write("\n")


def pattern_to_regex(pattern: str) -> re.Pattern[str]:
    out = ""
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if c == "*":
            if i + 1 < len(pattern) and pattern[i + 1] == "*":
                out += ".*"
                i += 2
                if i < len(pattern) and pattern[i] == "/":
                    out += "/?"
                    i += 1
                continue
            out += "[^/]*"
        elif c == "?":
            out += "[^/]"
        else:
            out += re.escape(c)
        i += 1
    return re.compile("^" + out + "$")


def is_test(path: str, patterns: list[str]) -> bool:
    path = path.replace(os.sep, "/")
    for pat in patterns:
        pat = pat.replace(os.sep, "/")
        if pattern_to_regex(pat).match(path):
            return True
        if "/" not in pat and fnmatch.fnmatch(os.path.basename(path), pat):
            return True
    return False


def changed_files(base: str, base_ref: str) -> list[str]:
    result = set()
    diff = git("diff", "--name-only", "--diff-filter=ACMRD", base_ref, "--")
    for line in diff.stdout.splitlines():
        if line.strip() and not line.strip().startswith(".tdd/"):
            result.add(line.strip())
    untracked = git("ls-files", "--others", "--exclude-standard")
    for line in untracked.stdout.splitlines():
        if line.strip() and not line.strip().startswith(".tdd/"):
            result.add(line.strip())
    return sorted(result)


def walk_files(base: str) -> Iterator[tuple[str, str]]:
    for current, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        for name in names:
            path = os.path.join(current, name)
            rel = os.path.relpath(path, base).replace(os.sep, "/")
            yield path, rel


def test_hashes(base: str, patterns: list[str]) -> dict[str, str]:
    hashes = {}
    for path, rel in walk_files(base):
        if is_test(rel, patterns):
            h = hashlib.sha256(open(path, "rb").read()).hexdigest()
            hashes[rel] = h
    return hashes


def run_cmd(base: str, command: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, shell=True, cwd=base, capture_output=True, text=True)


def write_log(base: str, name: str, result: subprocess.CompletedProcess[str]) -> str:
    os.makedirs(os.path.join(base, EVIDENCE_DIR), exist_ok=True)
    path = os.path.join(base, EVIDENCE_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"command: {result.args}\n")
        f.write(f"exit: {result.returncode}\n")
        f.write("--- stdout ---\n")
        f.write(result.stdout or "")
        f.write("\n--- stderr ---\n")
        f.write(result.stderr or "")
    os.chmod(path, 0o600)
    return os.path.relpath(path, base)


def fail(message: str, code: int = 1) -> NoReturn:
    print(message, file=sys.stderr)
    sys.exit(code)


def cmd_start(args: argparse.Namespace, base: str) -> None:
    if git("status", "--porcelain", "--untracked-files=all").stdout.strip():
        fail("working tree not clean. Commit or stash changes before start.")
    head = git("rev-parse", "HEAD")
    if head.returncode != 0:
        fail("repository has no commit. Create an initial commit before start.")
    state = {
        "feature": args.feature,
        "base": head.stdout.strip(),
        "tests": args.tests,
        "test_cmd": args.test_cmd,
        "check_cmd": args.check_cmd,
        "red_failure_regex": args.red_failure_regex,
        "max_attempts": args.max_attempts,
        "phase": "red",
        "attempts": 0,
        "test_hashes": {},
    }
    save_state(base, state)
    print("TDD started in red phase.")
    print("Allowed changes in red: tests only.")


def cmd_red(args: argparse.Namespace, base: str) -> None:
    state = load_state(base)
    if state["phase"] != "red":
        fail(f"phase is {state['phase']}, expected red")
    changed = changed_files(base, state["base"])
    tests_changed = [p for p in changed if is_test(p, state["tests"])]
    prod_changed = [p for p in changed if not is_test(p, state["tests"])]
    if prod_changed:
        fail("source files changed during red: " + ", ".join(prod_changed))
    if not tests_changed:
        fail("no test file changed during red")
    result = run_cmd(base, state["test_cmd"])
    log = write_log(base, "red.log", result)
    if result.returncode == 0:
        fail("test passed during red. A red test must fail before implementation.")
    output = (result.stdout or "") + "\n" + (result.stderr or "")
    if state.get("red_failure_regex") and not re.search(state["red_failure_regex"], output):
        fail("red output does not match red_failure_regex")
    state["test_hashes"] = test_hashes(base, state["tests"])
    state["red_tests"] = tests_changed
    state["red_log"] = log
    state["phase"] = "green"
    save_state(base, state)
    print("Red confirmed: test failed.")
    print("Evidence: " + log)
    print("Next: green phase, tests are read-only.")


def cmd_green(args: argparse.Namespace, base: str) -> None:
    state = load_state(base)
    if state["phase"] != "green":
        fail(f"phase is {state['phase']}, expected green")
    current = test_hashes(base, state["tests"])
    if current != state["test_hashes"]:
        fail("test files changed since red. Restore them or return to red.")
    changed = changed_files(base, state["base"])
    prod_changed = [p for p in changed if not is_test(p, state["tests"])]
    if not prod_changed:
        fail("no source file changed during green")
    result = run_cmd(base, state["test_cmd"])
    log = write_log(base, "green.log", result)
    if result.returncode != 0:
        state["attempts"] += 1
        save_state(base, state)
        left = state["max_attempts"] - state["attempts"]
        if left <= 0:
            fail("green failed and repair budget is exhausted. Stop and escalate to a human.")
        fail(f"green test failed. {left} attempt(s) left. Evidence: {log}")
    check = run_cmd(base, state["check_cmd"])
    check_log = write_log(base, "green-check.log", check)
    if check.returncode != 0:
        fail(f"scripts/check.py failed during green. Evidence: {check_log}")
    state["phase"] = "refactor"
    state["green_log"] = log
    state["green_check_log"] = check_log
    save_state(base, state)
    print("Green confirmed: focused test and project check passed.")
    print("Next: refactor phase, tests remain read-only.")


def cmd_refactor(args: argparse.Namespace, base: str) -> None:
    state = load_state(base)
    if state["phase"] != "refactor":
        fail(f"phase is {state['phase']}, expected refactor")
    current = test_hashes(base, state["tests"])
    if current != state["test_hashes"]:
        fail("test files changed during refactor. Restore them.")
    check = run_cmd(base, state["check_cmd"])
    log = write_log(base, "refactor-check.log", check)
    if check.returncode != 0:
        fail(f"scripts/check.py failed during refactor. Evidence: {log}")
    state["refactor_log"] = log
    state["phase"] = "review"
    save_state(base, state)
    print("Refactor check passed. Ready for fresh review.")
    print("No test file changed during the cycle.")


def cmd_review(args: argparse.Namespace, base: str) -> None:
    state = load_state(base)
    os.makedirs(os.path.join(base, EVIDENCE_DIR), exist_ok=True)
    changed = changed_files(base, state["base"])
    diff = git("diff", state["base"], "--")
    diff_path = os.path.join(base, EVIDENCE_DIR, "review.diff")
    md_path = os.path.join(base, EVIDENCE_DIR, "review.md")
    lines = [
        f"# TDD review handoff: {state['feature']}",
        "",
        f"- Phase: {state['phase']}",
        f"- Base: `{state['base']}`",
        f"- Test command: `{state['test_cmd']}`",
        f"- Check command: `{state['check_cmd']}`",
        f"- Red evidence: `{state.get('red_log', 'none')}`",
        f"- Green evidence: `{state.get('green_log', 'none')}`",
        f"- Refactor evidence: `{state.get('refactor_log', 'none')}`",
        "",
        "## Changed files",
        "",
    ]
    lines += [f"- `{p}`" for p in changed]
    lines += [
        "",
        "## Fresh review rule",
        "",
        "Give this file, the diff, the tests, the contracts, and the repository rules to a fresh session. "
        "Do not give it the author's chat history. The reviewer reports findings; a human decides and merges.",
    ]
    with open(os.path.join(base, EVIDENCE_DIR, "review.diff"), "w", encoding="utf-8") as f:
        f.write(diff.stdout or "")
    with open(os.path.join(base, EVIDENCE_DIR, "review.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("Review handoff written:")
    print(os.path.relpath(md_path, base))
    print(os.path.relpath(diff_path, base))


def cmd_status(args: argparse.Namespace, base: str) -> None:
    state = load_state(base)
    changed = changed_files(base, state["base"])
    print(
        json.dumps(
            {
                "feature": state["feature"],
                "phase": state["phase"],
                "base": state["base"],
                "attempts": state["attempts"],
                "changed_files": changed,
            },
            indent=2,
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic TDD phase gate")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("start")
    p.add_argument("--feature", required=True)
    p.add_argument("--tests", action="append", required=True)
    p.add_argument("--test-cmd", required=True)
    p.add_argument("--check-cmd", default="scripts/check.py")
    p.add_argument("--red-failure-regex", default="")
    p.add_argument("--max-attempts", type=int, default=3)
    p.set_defaults(func=cmd_start)
    for name, fn in [
        ("red", cmd_red),
        ("green", cmd_green),
        ("refactor", cmd_refactor),
        ("review", cmd_review),
        ("status", cmd_status),
    ]:
        p = sub.add_parser(name)
        p.set_defaults(func=fn)
    args = parser.parse_args()
    base = root()
    args.func(args, base)


if __name__ == "__main__":
    main()
