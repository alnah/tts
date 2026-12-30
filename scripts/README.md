# Script contract

`scripts/` holds the command entrypoints for this repository. Each file has one purpose, and the exit code tells a caller whether the gate passed.

## What this contract does

Each command has one purpose. The exit code tells a caller whether the gate passed. The CI workflow calls `scripts/check.py` and adds no language setup of its own.

## Problem

Gate scripts often drift between branches and machines. A missing gate can pass silently if the runner skips it. A gate can also fail without enough output to diagnose the failure.

The rules below prevent those failure modes.

## Response

### Commands

| Command | Purpose | Exit code |
| --- | --- | --- |
| `scripts/check.py` | Run format, lint, deadcode, typecheck, test, build, docs, repo, and config gates | 0 when every gate passes |
| `scripts/tdd_gate.py` | Enforce red, green, and refactor phases around one session | Non-zero on phase violation |
| `scripts/format.py` | Format source files | Non-zero on failure |
| `scripts/lint.py` | Report static analysis findings | Non-zero on failure |
| `scripts/typecheck.py` | Check static types | Non-zero on failure |
| `scripts/test.py` | Run the test suite | Non-zero on failure |
| `scripts/build.py` | Build the project artifacts | Non-zero on failure |
| `scripts/deadcode.py` | Report dead code | Non-zero on failure |
| `scripts/config.py` | Validate manifest and workflows | Non-zero on failure |
| `scripts/eval_emails.py` | Run golden spoken-form evaluation | Non-zero below threshold |

### Implementation

All command entrypoints are executable Python files under `scripts/`. Shell files under `scripts/` remain thin POSIX wrappers for repository checks.

### Rules

1. Keep one stable entrypoint per task under `scripts/`.
2. `scripts/check.py` fails when a gate is missing. It does not skip the gate.
3. Each gate prints the failing command and enough output to diagnose the failure.
4. A gate must work on a fresh clone after dependency installation.
5. The CI workflow calls `scripts/check.py` and adds no language setup of its own.

## Evaluation

`scripts/check.py` passes only when every gate passes. A missing gate returns an error. The implementation table shows where each behavior lives, so a change to a gate has one obvious target file.
