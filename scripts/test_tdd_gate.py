#!/usr/bin/env python3
"""Tests for the deterministic TDD phase gate."""

import os
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATE = os.path.join(ROOT, "scripts", "tdd-gate.sh")


def run(cmd: list[str], cwd: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def setup(tmp: str) -> None:
    run(["git", "init", "-q"], tmp)
    run(["git", "config", "user.email", "test@example.invalid"], tmp)
    run(["git", "config", "user.name", "Test"], tmp)
    os.makedirs(os.path.join(tmp, "tests"), exist_ok=True)
    open(os.path.join(tmp, "app.txt"), "w").write("one\n")
    open(os.path.join(tmp, "tests", "test_feature.txt"), "w").write("test one\n")
    run(["git", "add", "."], tmp)
    run(["git", "commit", "-qm", "initial"], tmp)


def start(tmp: str) -> subprocess.CompletedProcess[str]:
    return run(
        [
            "sh",
            GATE,
            "start",
            "--feature",
            "demo",
            "--tests",
            "tests/**",
            "--test-cmd",
            "sh -c 'grep -q two app.txt'",
            "--check-cmd",
            "true",
        ],
        tmp,
    )


def test_happy_path() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        setup(tmp)
        assert start(tmp).returncode == 0
        open(os.path.join(tmp, "tests", "test_feature.txt"), "a").write("case two\n")
        r = run(["sh", GATE, "red"], tmp)
        assert r.returncode == 0, r.stderr
        open(os.path.join(tmp, "app.txt"), "w").write("two\n")
        r = run(["sh", GATE, "green"], tmp)
        assert r.returncode == 0, r.stderr
        r = run(["sh", GATE, "refactor"], tmp)
        assert r.returncode == 0, r.stderr
        r = run(["sh", GATE, "review"], tmp)
        assert r.returncode == 0, r.stderr
        assert os.path.exists(os.path.join(tmp, ".tdd/evidence/review.md"))


def test_red_rejects_source_change() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        setup(tmp)
        assert start(tmp).returncode == 0
        open(os.path.join(tmp, "app.txt"), "w").write("two\n")
        r = run(["sh", GATE, "red"], tmp)
        assert r.returncode != 0
        assert "source files changed during red" in r.stderr


def test_green_rejects_test_change() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        setup(tmp)
        assert start(tmp).returncode == 0
        open(os.path.join(tmp, "tests", "test_feature.txt"), "a").write("case two\n")
        assert run(["sh", GATE, "red"], tmp).returncode == 0
        open(os.path.join(tmp, "tests", "test_feature.txt"), "a").write("extra\n")
        open(os.path.join(tmp, "app.txt"), "w").write("two\n")
        r = run(["sh", GATE, "green"], tmp)
        assert r.returncode != 0
        assert "test files changed since red" in r.stderr


if __name__ == "__main__":
    test_happy_path()
    test_red_rejects_source_change()
    test_green_rejects_test_change()
    print("TDD gate tests passed.")
