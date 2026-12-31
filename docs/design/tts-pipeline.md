# Design: TTS pipeline

| Field | Value |
| --- | --- |
| Author | alnah |
| Date | 2026-12-30 |
| Status | Accepted |
| Related ADR | [ADR-0003](../adr/0003-split-chunk-cache-and-8bit-default.md) |

`python -m tts` turns a text or Markdown file into one wav. Long input needs chunking, resume, pauses, and guards against model loops. The model runs behind MLX on Apple Silicon. Text preprocessing is deterministic and testable everywhere.

## Goals

- One command from input file to final wav.
- Resumable chunk cache.
- Deterministic, tested text preprocessing.
- Three modes: preset voice, voice design, and voice clone.
- Four language profiles: French, English, Spanish, and Brazilian Portuguese.

## Non-goals

- Realtime streaming.
- Speed control.
- Multi-voice or multi-language switching inside one run.
- Translation between languages.

## Constraints

- `mlx-audio` runs only on Apple Silicon. Keep imports lazy.
- Output: 24 kHz mono PCM 16-bit.
- Never allow temperature 0.

## Options

| Option | Benefits | Costs | Main risk |
| --- | --- | --- | --- |
| Whole-file synthesis | Simple | No resume, loop risk | Lost work |
| Sentence chunks with disk cache | Resumable, bounded failure | Prosody breaks at chunk edges | Stitching artifacts |
| Streaming generation | Low latency | Not needed for batch | Complexity |

## Proposal

Normalise input, optionally expand spoken forms, and split text into sentence-aligned chunks near 320 characters with a 600-character hard cap. Generate each chunk, cache it, concatenate the chunks with pauses, normalise output peak to 0.99, and write the final wav atomically.

## Module map

- `tts/cli.py`: CLI and synthesis loop.
- `tts/text.py`: text normalisation, spoken forms, and chunk planning.
- `tts/synthesis.py`: reference loading through the public `mlx_audio.utils.load_audio`, chunk cache, token cap, normalization, and concatenation.
- `tests/test_text.py`, `tests/test_synthesis.py`, `tests/test_cli.py`: unit tests.
- `docs/`: records and rules.
- `samples/`: sample inputs.
- `ref/`: local reference metadata and transcripts. Wav files stay untracked.

## Interfaces and contracts

- CLI flags: input path, `--model`, `--lang`, `--voice`, `--instruct`, `--ref-audio`, `--ref-text`, chunking and pause options, sampling overrides, cache options, `--say-numbers`, and `--dry-run`.
- `--lang` accepts `auto`, `french`, `english`, `spanish`, `portuguese`, and aliases. `--say-numbers` requires an explicit language.
- `--ref-audio` requires an existing file and `--ref-text`; `--ref-text` requires `--ref-audio`, and `--ref-audio` cannot combine with `--voice` or `--instruct`. Temperature must be finite and greater than zero. Token and chunk limits must be positive and pauses must be non-negative.
- `split_chunks(text, target, hard_max) -> list[(chunk_text, paragraph_break_before)]`.
- `chunk_token_cap(chunk)` returns `max(128, int(len(chunk) * 2.2) + 64)` unless `--max-tokens` overrides it.
- `synthesize_chunk(part, chunk, generate_chunk, sample_rate, overwrite, max_tokens)` reads a cached wav or calls the generator, writes the cache file, and rejects empty audio.
- `concat_chunks(chunks, sample_rate, pause_seconds, paragraph_pause_seconds)` concatenates chunk audio with pauses.
- Cache files: `<output>.parts/NNNN.wav` plus a `.key` sidecar, indexed from 1. The key covers chunk text, sample rate, token cap, and synthesis parameters such as model, voice, language, reference audio, and temperature. Stale entries regenerate. Writes are atomic and cached files are validated for sample rate, mono audio, and non-empty content.

## Fixtures and fakes

Tests call pure functions with fixed strings. Synthesis tests use a fake generator that returns a fixed float array. They cover generation, cache hit, overwrite, empty audio, pauses, and concatenation without loading a model.

## Risks

- Degenerate loops: mitigated by the per-chunk token cap and duration warning.
- Misread emails and raw phone formats: mitigated by `--say-numbers` and documented limits.
- Missing diacritics mangle French, Spanish, and Portuguese: the tool warns on ASCII text in those languages.
- Chunk-boundary prosody: keep chunks sentence-aligned.

## Validation

- `scripts/check.py` with unit tests for numbers, ordinals, spoken forms, language selection, normalisation, diacritics warning, and chunk splitting across the four language profiles.
- Manual synthesis check with `--dry-run` and a small sample.

## Links

- Decision record: [ADR-0003](../adr/0003-split-chunk-cache-and-8bit-default.md)
- Specification: [spec.md](../spec.md)
- Diagram: [pipeline.md](../architecture/pipeline.md)
