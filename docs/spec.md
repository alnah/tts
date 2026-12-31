# Project specification

This project provides local text to speech and voice cloning for batch audiobook generation in French, English, Spanish, and Brazilian Portuguese. One operator uses it on an Apple Silicon machine (M5, 32 GB) to turn Markdown or text files into single wav files without cloud services.

## Goals

- Generate clean speech in French, English, Spanish, and Brazilian Portuguese from text or Markdown files with one command.
- Clone a reference voice in any supported language or design a voice from a text description.
- Keep long-form generation resumable chunk by chunk.
- Run fully local on Apple Silicon with MLX.
- Rewrite numbers, ordinals, phone numbers, postal codes, emails, and decimals into spoken words for the selected language on request.

## Non-goals

- Realtime voice agent or low first-token latency.
- Cloud API, multi-user server, or hosted deployment.
- Languages beyond French, English, Spanish, and Brazilian Portuguese.
- Automatic translation between languages.
- Speed control: `mlx-audio` does not implement `speed` for this model.
- Reference audio rights management.

Cloud TTS costs money per character, sends text to a third party, and gives little control over pronunciation and voice identity. Local models exist. Long-form generation still needs chunking, resumable caching, pause management, and guards against degenerate loops.

## Constraints

- Apple Silicon only for synthesis (MLX). Pure text logic and tests run on any platform.
- Python 3.13.
- Models are large local weights authored under Apache-2.0, stored outside Git.
- Reference audio requires consent and rights.

## Functional requirements

- The system must load a Qwen3-TTS model from a local directory or a Hugging Face id.
- The system must support three modes: preset voice plus style, voice design from a description, and voice cloning from reference audio plus transcript. It must reject missing reference files and incompatible reference flags before loading the model, and report synthesis failures without a traceback.
- The system must accept `french`, `english`, `spanish`, `portuguese`, common aliases (`fr`, `en`, `es`, `pt`, `pt-br`), and `auto` for `--lang`, and reject unknown languages.
- The system must split input into sentence-aligned chunks with configurable target and hard maximum sizes.
- The system must cache each chunk wav with a key derived from chunk text and synthesis parameters, resume from matching entries unless `--overwrite` is set, and regenerate stale entries.
- The system must concatenate chunks with inter-chunk and paragraph pauses, normalise peak to 0.99, and write the output wav atomically.
- The system must refuse a non-finite sampling temperature, a temperature of zero or below, non-positive token or chunk limits, and negative pauses.
- The system must warn when French, Spanish, or Portuguese text has zero diacritics.
- The system must cap generated tokens per chunk and warn on runaway output.
- The system must rewrite safe spoken forms for numbers, ordinals, decimals, phones, postal codes, and emails in the selected language when `--say-numbers` is set. It must require an explicit `--lang` with `--say-numbers`.
- The system must support `--dry-run` to print the chunk plan without loading a model.

## Non-functional requirements

- Batch throughput near 2x realtime with 8-bit models and near 1.3x with bf16.
- Peak memory around 5.6 GB with 8-bit and 7.4 GB with bf16.
- Output: 24 kHz mono wav, PCM 16-bit.
- Resume must survive an interrupted run without regenerating cached chunks.

## Acceptance criteria

- `scripts/check.py` passes: format, lint, deadcode, typecheck, test, build, text, documentation drift, repository checks, and config.
- Tests cover number spelling, ordinals, digits, phone pairs, spoken-form expansion, markdown normalisation, diacritics warning, language aliases and rejection, chunk splitting including paragraph breaks and hard maximum, chunk generation, cache hit, overwrite, empty audio, pause concatenation through a fake generator, and the CLI synthesis loop through a fake model loader.
- `python -m tts samples/sample_fr.md --model models/Qwen3-TTS-12Hz-1.7B-Base-8bit --dry-run` prints the chunk plan for `samples/sample_fr.md` without loading a model. The CLI accepts `--lang pt-br` and rejects unknown language codes.
- A cached chunk wav in `<output>.parts/` is reused on the next run and regenerated with `--overwrite`.
- `scripts/eval_emails.py` passes the golden text dataset in `evals/emails.jsonl` with score 1.0.
- `scripts/eval_emails.py --audio` reports audio/ASR pass rate against a configurable threshold. The current email baseline is tracked, not hidden.

## Open questions

- 8-bit vs bf16 fidelity by ear: owner alnah, no due date.
- Email "arobase" reliability: needs a golden audio/ASR evaluation.

## Related documents

- Feature specifications: `specs/`
- Decisions: `docs/adr/`
- Design documents: `docs/design/`
- Architecture diagrams: `docs/architecture/`
