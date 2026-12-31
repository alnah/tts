# Changelog

This file records notable changes to the project. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Latest changes

The `Unreleased` section lists changes that are ready but not tagged yet. Start here when you need current behaviour.

## Releases and changes

### [Unreleased]

#### Added

- Support French, English, Spanish, and Brazilian Portuguese in the text layer and CLI: language aliases, language-specific numbers, ordinals, decimals, emails, digits, and diacritics warnings.
- Tooling chain: format check mode, repository checks, Dependabot `uv` updates, strict pytest with branch coverage, pre-commit hooks, vulture, validate-pyproject, actionlint, and golden spoken-form evaluation with optional ASR.
- Chunk synthesis helpers cover generation, cache hit, overwrite, empty audio, and pause concatenation through a fake generator.
- Project-keel layout: docs, ADRs, design and architecture records, quality guides, operations runbook, agent skills, and gates.
- Python gate entrypoints in `scripts/` (`format`, `lint`, `typecheck`, `test`, `build`, `check`, `tdd`).
- Unit tests for text helpers and chunk planning.
- `pyproject.toml` with optional `tts` extra for `mlx-audio` and a `uv.lock` lock file.
- Fix paragraph-break flags in `split_chunks` so the pause lands between paragraphs.
- Collapse consecutive blank lines in `normalize`.

#### Changed

- Manage dependencies with `uv` and `pyproject.toml` instead of `requirements.txt`.
- Keep command entrypoints directly in `scripts/`. Remove the extra wrapper directory and call the Python entrypoints directly.
- Adapt project-keel docs, skills, templates, and checks to the local TTS workflow. Remove the unused Spec Kit constitution and generic start guide.
- Split `audiobook.py` into the `tts` package: `tts.cli`, `tts.text`, and `tts.synthesis`. Run with `python -m tts` or the `tts` console script.

#### Fixed

- Paragraph pause was attached to the wrong chunk.
- Repeated blank lines survived normalisation.

#### Security

- Ignore models, generated audio, reference wavs, and local environment files in Git.

### [0.1.0] - 2026-11-12

#### Added

- Local French TTS and voice cloning script `audiobook.py` with chunking, cache, resume, and spoken-form rewriting.
- Bundled reference metadata and sample texts.

## Change context

The first release provided one script. Later changes split the work into stable commands, added automated checks, and moved task logic into Python. The security entry explains why large local assets stay outside Git. The fixed entries explain two text and timing bugs that earlier versions had.
