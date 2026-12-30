# ADR-0003: Split chunk cache and 8-bit default model

| Field | Value |
| --- | --- |
| Status | Accepted |
| Date | 2026-12-30 |
| Deciders | alnah |

## Context

Long-form generation takes minutes. The model can loop on one sentence and emit minutes of audio. Running the whole book in one call loses all work on failure. Two model precisions are available: 8-bit and bf16. 8-bit is 1.5 to 1.7 times faster with 5.6 GB peak memory. bf16 peaks at 7.4 GB.

## Decision

Split input into sentence-aligned chunks, synthesize each chunk once, cache its wav in `<output>.parts/`, and concatenate the chunks on completion. Use 8-bit as the bulk default and bf16 when fidelity matters.

## Alternatives considered

| Alternative | Benefits | Drawbacks | Reason rejected |
| --- | --- | --- | --- |
| Single call over full text | Simplest code | No resume, context limits, one loop ruins everything | Fragile |
| In-memory cache only | No files | Loses work on crash or interrupt | No resume |
| bf16 only | Maximum fidelity | Slower and more memory | Throughput for bulk |
| 8-bit only | Fastest | Unverified by ear | Keep bf16 option |

## Consequences

- Prosody does not span chunk boundaries. Chunks stay sentence-aligned.
- You can repair one chunk by deleting its wav file.
- The chunk token cap `2.2 * chars + 64` and the runaway warning guard against loops.
- Per-chunk pauses are explicit. `speed` is not implemented.
- Follow-up: A/B listen 8-bit against bf16 on a representative French sample.

## Links

- Design document: [audiobook-pipeline.md](../design/audiobook-pipeline.md)
- Specification: [spec.md](../spec.md)
- Related ADRs: [ADR-0002](0002-use-qwen3-tts-on-mlx.md)
