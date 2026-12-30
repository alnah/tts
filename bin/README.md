# Command contract

`bin/` gives every project the same command names. A language adapter supplies the scripts for an application project. The template itself ships a maintenance adapter for its Markdown and shell checks.

## Commands

| Command | Purpose | Exit code |
| --- | --- | --- |
| `bin/check` | Run format, lint, deadcode, typecheck, test, build, docs, repo, and config gates | 0 when every gate passes |
| `bin/tdd` | Enforce red, green, and refactor phases around one session | Non-zero on phase violation |
| `bin/format` | Format source files | Non-zero on failure |
| `bin/lint` | Report static analysis findings | Non-zero on failure |
| `bin/typecheck` | Check static types | Non-zero on failure |
| `bin/test` | Run the test suite | Non-zero on failure |
| `bin/build` | Build the project artifacts | Non-zero on failure |
| `bin/deadcode` | Report dead code | Non-zero on failure |
| `bin/config` | Validate manifest and workflows | Non-zero on failure |
| `bin/eval` | Run golden spoken-form evaluation | Non-zero below threshold |

## Rules

1. An application project gets its gate scripts from its language adapter. The template repository keeps only its own maintenance scripts.
2. `bin/check` fails when a gate is missing. It does not skip the gate.
3. Each gate prints the failing command and enough output to diagnose the failure.
4. A gate must work on a fresh clone after dependency installation.
5. The CI workflow calls `bin/check` and adds no language setup of its own.

## Python implementation

`bin/` entries are small Python executables that delegate to Python modules in `scripts/`:

| Entry | Implementation |
| --- | --- |
| `bin/check` | `scripts/check.py` |
| `bin/format` | `scripts/format.py` |
| `bin/lint` | `scripts/lint.py` |
| `bin/typecheck` | `scripts/typecheck.py` |
| `bin/test` | `scripts/test.py` |
| `bin/build` | `scripts/build.py` |
| `bin/deadcode` | `scripts/deadcode.py` |
| `bin/config` | `scripts/config.py` |
| `bin/tdd` | `scripts/tdd_gate.py` |
| `bin/eval` | `scripts/eval_emails.py` |

Repository maintenance checks live in `scripts/` too. The `scripts/check-text.sh`, `scripts/check-doc-drift.sh`, `scripts/audit-repo.sh`, and `scripts/tdd-gate.sh` files stay as thin POSIX wrappers because `project-keel` checks require those names. Their logic is Python: `check_text.py`, `check_doc_drift.py`, `audit_repo.py`, and `tdd_gate.py`.

## Add an adapter

Read [adapters/README.md](../adapters/README.md). Add the scripts to `bin/` or link them from your adapter. Run `bin/check` and keep the output in the pull request.
