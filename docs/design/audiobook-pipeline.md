# Design: Audiobook pipeline

| Field | Value |
| --- | --- |
| Author | alnah |
| Date | 2026-12-30 |
| Status | Accepted |
| Related ADR | [ADR-0003](../adr/0003-split-chunk-cache-and-8bit-default.md) |

## Context

`audiobook.py` turns a text or Markdown file into one wav. Long input needs chunking, resume, pauses, and guards against model loops. The model lives behind MLX on Apple Silicon, while text preprocessing is deterministic and testable everywhere.

## Goals

- One command from input file to final wav.
- Resumable chunk cache.
- Deterministic, tested text preprocessing.
- Three modes: preset voice, voice design, voice clone.

## Non-goals

- Realtime streaming.
- Speed control.
- Multi-voice or multi-language switching inside one run.

## Constraints

- `mlx-audio` only on Apple Silicon; keep imports lazy.
- Output 24 kHz mono PCM 16-bit.
- Never allow temperature 0.

## Options

| Option | Benefits | Costs | Main risk |
| --- | --- | --- | --- |
| Whole-file synthesis | Simple | No resume, loop risk | Lost work |
| Sentence chunks with disk cache | Resumable, bounded failure | Prosody breaks at chunk edges | Stitching artifacts |
| Streaming generation | Low latency | Not needed for batch | Complexity |

## Proposal

Normalise input, optionally expand spoken forms, split into sentence-aligned chunks near 320 characters with a 600-character hard cap, generate each chunk, cache it, then concatenate with pauses.

## Module map

- `audiobook.py`: CLI, pure text helpers, chunk planning, synthesis loop, concatenation.
- `tests/test_audiobook.py`: pure helper and chunk planning tests.
- `docs/`: records and rules.
- `samples/`: sample inputs.
- `ref/`: local reference metadata and transcripts; wav files stay untracked.

## Interfaces and contracts

- CLI flags: input path, `--model`, `--lang`, `--voice`, `--instruct`, `--ref-audio`, `--ref-text`, chunking and pause options, sampling overrides, cache options, `--say-numbers`, `--dry-run`.
- `--ref-audio` requires `--ref-text`; temperature must be greater than zero.
- `split_chunks(text, target, hard_max) -> list[(chunk_text, paragraph_break_before)]`.
- `chunk_token_cap(chunk)` returns `max(128, int(len(chunk) * 2.2) + 64)` unless `--max-tokens` overrides it.
- `synthesize_chunk(part, chunk, generate_chunk, sample_rate, overwrite, max_tokens)` reads a cached wav or calls the generator, writes the cache file, and rejects empty audio.
- `concat_chunks(chunks, sample_rate, pause_seconds, paragraph_pause_seconds)` concatenates chunk audio with pauses.
- Cache files: `<output>.parts/NNNN.wav`, indexed from 1.

## Fake inputs and fake adapters

Tests call pure functions with fixed strings. Synthesis tests use a fake generator returning a fixed float array to cover generation, cache hit, overwrite, empty audio, pauses, and concatenation; no model load needed.

## Risks

- Degenerate loops: mitigated by per-chunk token cap and duration warning.
- Emails and raw phone formats misread: mitigated by `--say-numbers`, documented limits.
- Missing diacritics mangle French: warning on ASCII French text.
- Chunk-boundary prosody: keep chunks sentence-aligned.

## Validation

- `bin/check` with unit tests for numbers, ordinals, spoken forms, normalisation, diacritics warning, and chunk splitting.
- Manual synthesis check with `--dry-run` and a small sample.

## Links

- Decision record: [ADR-0003](../adr/0003-split-chunk-cache-and-8bit-default.md)
- Specification: [spec.md](../spec.md)
- Diagram: [pipeline.md](../architecture/pipeline.md)
