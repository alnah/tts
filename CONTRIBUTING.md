# Contributing

The same steps apply to a human contributor and to an AI agent.

## Before you start

1. Read [README.md](README.md) and [AGENTS.md](AGENTS.md).
2. Check the existing conventions in the repository. An existing convention comes before a personal preference.
3. Start from an issue or a feature specification. State the problem and the expected outcome.

## Change flow

1. Create a short branch from the main branch.
2. Keep one intention per branch.
3. Add or update the test first. Watch it fail.
4. Write the smallest change that makes the test pass.
5. Refactor while the tests stay green.
6. Update the documents that the change affects.
7. Run `bin/check`.
8. Open a pull request with the goal, the changes, the evidence, and the risks.

## Commits

1. Stage explicit paths. Inspect `git status`, `git diff`, and `git diff --cached`.
2. Keep one intention per commit. Keep refactor and behaviour changes in separate commits.
3. Write `type: imperative summary`. Use `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `build`, or `ci`.
4. Add a body when the reason is not obvious. Wrap the body near 72 characters.
5. Do not commit secrets, `.env`, `.tdd/` evidence, build artifacts, or unrelated edits.
6. Do not push unless a human asks.

## Documents to update

| Change | Document |
| --- | --- |
| Expensive-to-reverse choice | New ADR in `docs/adr/` |
| Design trade-off | Design document in `docs/design/` |
| User-visible feature | Feature specification in `specs/` |
| Architecture structure | Diagram in `docs/architecture/` |
| Security rule | `docs/quality/security.md` |

## Versions

Add a changelog entry when a change affects users. Follow `CHANGELOG.md`. Do not edit a released entry.

## Review

A reviewer checks the goal, the design, the tests, the evidence, and the documents. A human merges the pull request. Read [docs/quality/review.md](docs/quality/review.md) for the checklist.

## Security

Do not commit secrets. Report a security issue through the channel named in [docs/quality/security.md](docs/quality/security.md).

## Optional Spec Kit flow

When the project enables Spec Kit, the workflow follows the specification folders in `specs/`:

1. Check the project constitution in `.specify/memory/constitution.md`.
2. Run the specification step.
3. Clarify open questions.
4. Create the plan.
5. Create the tasks.
6. Check consistency.
7. Implement.
8. Run convergence and review the remaining gaps.

See [specs/README.md](specs/README.md) and [adapters/spec-kit/README.md](adapters/spec-kit/README.md).
