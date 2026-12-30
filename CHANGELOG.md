# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Tooling chain: format check mode, repository checks, Dependabot uv updates, strict pytest with branch coverage, pre-commit hooks, vulture, validate-pyproject, actionlint, and golden spoken-form evaluation with optional ASR.
- Chunk synthesis helpers cover generation, cache hit, overwrite, empty audio, and pause concatenation through a fake generator.
- Project-keel layout: docs, ADRs, design and architecture records, quality guides, operations runbook, agent skills, and gates.
- Python adapter gates in `bin/` (`format`, `lint`, `typecheck`, `test`, `build`, `check`, `tdd`).
- Unit tests for text helpers and chunk planning.
- `pyproject.toml` with optional `tts` extra for `mlx-audio` and a `uv.lock` lock file.
- Fix paragraph-break flags in `split_chunks` so the pause lands between paragraphs.
- Collapse consecutive blank lines in `normalize`.

### Changed

- Manage dependencies with `uv` and `pyproject.toml` instead of `requirements.txt`.
- Uniformize commands in Python: `bin/*` executables delegate to Python modules in `scripts/`; shell files under `scripts/` stay as thin wrappers for project-keel compatibility.

### Fixed

- Paragraph pause was attached to the wrong chunk.
- Repeated blank lines survived normalisation.

### Security

- Ignore models, generated audio, reference wavs, and local environment files in Git.

## [0.1.0] - 2026-11-12

### Added

- Local French TTS and voice cloning script `audiobook.py` with chunking, cache, resume, and spoken-form rewriting.
- Bundled reference metadata and sample texts.
