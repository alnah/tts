# Agent guide

Read this file before your first edit.

## Project context

This repository contains a local text to speech tool for Apple Silicon. It supports French, English, Spanish, and Brazilian Portuguese. Read the user request, the feature specification, the ADRs, and the tests as the source of truth. Do not rely on comments alone.

Read these files in order:

1. [README.md](README.md): repository map and usage.
2. [.agents/README.md](.agents/README.md): skill catalog and order.
3. [docs/spec.md](docs/spec.md): project goals, requirements, and acceptance criteria.
4. [docs/README.md](docs/README.md): documentation map and update rules.
5. [docs/adr/README.md](docs/adr/README.md): how this repository records decisions.
6. [docs/architecture/README.md](docs/architecture/README.md): diagram rules.

Several constraints can break a run or a review.

1. Keep the pure text helpers in `tts/text.py` free of MLX imports. MLX loads lazily inside `tts/cli.py` and `tts/synthesis.py`.
2. Never pass `--temperature 0`: the model loops and emits minutes of audio.
3. French, Spanish, and Portuguese text keeps real diacritics. The model reads the literal spelling.
4. Do not commit models, generated audio, reference audio, or `.venv`. See `.gitignore`.
5. The chunk cache lives in `<output>.parts/`. Delete one file to regenerate only that chunk.
6. Reference audio needs consent and rights. Do not add a new reference without confirmation.
7. Models are local weights under Apache-2.0. Do not vendor them into Git.
8. Do not weaken a gate to make a change pass. Report the failure and the reason.
9. Update documents, ADRs, and diagrams in the same change that makes them true.
10. A human merges and pushes. Do not push unless a human asks.

## Commands and workflow

Environment setup:

```sh
uv sync --group dev --extra tts
```

`--extra tts` installs `mlx-audio`, which is available only on Apple Silicon. The pure text logic and tests run without it.

| Command | Purpose |
| --- | --- |
| `scripts/check.py` | Run every project gate: format, lint, deadcode, typecheck, test, build, text, documentation drift, repository checks, and config. |
| `scripts/tdd_gate.py` | Enforce red, green, and refactor phases around one implementation session. |
| `scripts/check-doc-drift.sh code doc` | Report when code changed after its document. |

Work with an AI assistant:

1. Read the request, the specification, the design, the relevant decision records, and the matching skill in [.agents/README.md](.agents/README.md). Load one skill only. Never read all skill files.
2. For code changes, run `scripts/tdd_gate.py start` and follow [tdd-gate.md](docs/quality/tdd-gate.md) through red, green, refactor, and review.
3. Run `scripts/check.py` before review. Give the diff, the specification link, and the evidence to a fresh reviewer. A human merges.

Commit rules:

- Stage explicit paths and inspect `git diff --cached` before you commit.
- Keep one intention per commit. Keep a refactor commit separate from a behaviour change.
- Use `type: imperative summary`, with `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `build`, or `ci`.
- Do not commit secrets, `.env`, `.tdd/` evidence, build artifacts, or unrelated edits.

## When to write a document

| Situation | Document |
| --- | --- |
| A choice is expensive to reverse | ADR in `docs/adr/` |
| Design trade-offs are not obvious | Design document in `docs/design/` |
| A feature changes user-visible behaviour | Feature specification in `specs/` |
| An architecture view needs an update | Diagram in `docs/architecture/` |
| A process changes | Update the relevant guide in `docs/` |

## Where the details live

- Documentation map: [docs/README.md](docs/README.md)
- Design documents: [docs/design/README.md](docs/design/README.md)
- Design rules: [docs/design/principles.md](docs/design/principles.md)
- Coding rules: [docs/quality/coding.md](docs/quality/coding.md)
- Refactoring and performance: [docs/quality/improvement.md](docs/quality/improvement.md)
- Decision records: [docs/adr/README.md](docs/adr/README.md)
- Diagrams: [docs/architecture/README.md](docs/architecture/README.md)
- Testing: [docs/quality/testing.md](docs/quality/testing.md)
- Review: [docs/quality/review.md](docs/quality/review.md)
- Security: [docs/quality/security.md](docs/quality/security.md)
- Operations: [docs/operations/runbook.md](docs/operations/runbook.md)
- AI workflow: [docs/agents/ai-workflow.md](docs/agents/ai-workflow.md)
- Feature specifications: [specs/README.md](specs/README.md)

## Facts not visible in the code

- `ref/marius_ref.wav` comes from a user-provided `reference.mp3`. Rights and consent are required before sharing or publishing it.
- Nobody has A/B-verified 8-bit and bf16 outputs by ear. ASR is clean on both.
- Emails remain the weak spot. The model reads the spelled form, but no ASR here confirms that "arobase" lands cleanly.
