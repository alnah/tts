# ADR-0002: Use Qwen3-TTS on MLX for local French TTS

| Field | Value |
| --- | --- |
| Status | Accepted |
| Date | 2026-12-30 |
| Deciders | alnah |

## Context

The project needs local French text-to-speech and voice cloning on an Apple M5 with 32 GB of unified memory. Cloud endpoints add per-character cost and send manuscript text to a third party. The machine has no CUDA.

## Decision

Use Qwen3-TTS 1.7B 12 Hz through MLX (`mlx-audio 0.6.5`) with local model weights. Keep the text preprocessing and chunking layer independent of MLX so it is testable on any platform.

## Alternatives considered

| Alternative | Benefits | Drawbacks | Reason rejected |
| --- | --- | --- | --- |
| Cloud TTS API | No local compute, many preset voices | Cost per character, data leaves the machine, no cloning control | Privacy and cost |
| `llama.cpp llama-tts` (GGUF) | Single Metal binary, cloning via speaker file | No preset voices, no voice design, no server | Fewer modes |
| Official `qwen-tts` PyTorch MPS | Reference implementation | Needs float32 for cloning, around 10 GB RAM, much slower | Throughput and memory |
| Qwen3-TTS on MLX | Fast, 5.6 GB with 8-bit, cloning, voice design, preset voices, OpenAI-compatible server | Apple Silicon only, young package | Chosen |

## Consequences

- Synthesis is tied to Apple Silicon and `mlx-audio`. Linux CI cannot run model generation.
- Models are 13 GB of local weights, kept outside Git and fetched separately.
- Pure logic tests stay portable. Model tests are manual or marked slow.
- `mlx-audio` is an optional dependency extra so tests install without it.
- Follow-up: evaluate email spelling and 8-bit fidelity with a golden audio/ASR set.

## Links

- Design document: [audiobook-pipeline.md](../design/audiobook-pipeline.md)
- Specification: [spec.md](../spec.md)
- Related ADRs: [ADR-0001](0001-record-architecture-decisions.md)
