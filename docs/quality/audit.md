# Repository audit

Use this guide to evaluate another repository against the project-keel contracts. The audit is static and read-only. It compares evidence and reports gaps; it does not modify the target repository.

## Safety

1. Clone the target repository in a container or a virtual machine.
2. Remove credentials and production access from the audit environment.
3. Read the CI workflows and scripts before you run any command from the target.
4. Do not run an unknown install, build, or test command on your host.
5. Do not copy target secrets, logs, or personal data into the report.

## Run the static report

```sh
scripts/audit-repo.sh /path/to/target /tmp/audit.md
```

The script checks for expected artifacts, CI, tests, security files, release records, typography, and relative links. It does not execute target scripts.

## Phase grid

| Phase | What to verify | Evidence |
| --- | --- | --- |
| 1 Cadrage | Problem, scope, non-goals, definition of done, decisions | spec, ADR, design doc, diagram |
| 2 Fondations | Formatter, linter, types, lockfile, CI, agent instructions | configs, workflows, `AGENTS.md` |
| 3 Conception | Types, boundaries, pure functions, dependency injection | design rules, code, diagrams |
| 4 Implémentation | Plan, small changes, names, errors, comments | pull requests, diffs, rules |
| 5 Vérification | Tests, edge cases, review, security, debug method | test files, CI runs, evidence in PR |
| 6 Livraison | Refactor separation, measurements, flags, rollback | benchmarks, runbook, release notes |

For each item, use one status: `present`, `partial`, `absent`, or `not verifiable`. Cite a file, a line, or a command output.

## Findings

Classify each finding:

- Blocking: security exposure, data loss risk, missing CI, no test on a critical path.
- Major: no decision record, no types at a boundary, no rollback path.
- Minor: naming, incomplete docs, weak tooling.
- Observation: an acceptable choice that differs from project-keel.

Each finding states the file or command, the evidence, the impact, and a concrete fix.

## Limits

- The report is a checklist. Do not derive a score from it.
- When a missing tool makes a check impossible, report `not verifiable`.
- Branch protection, labels, and security settings live on the hosting platform. Check them with the platform CLI or UI.
- Run the target gates in an isolated environment. Keep the command and output in the audit notes.
- Text and AI-writing review uses `docs/quality/testing.md`, `.agents/skills/review-text/SKILL.md`, and ISO 24495-1 principles.
