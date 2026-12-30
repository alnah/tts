# Pipeline

## Situation

This view answers one question: how does one input file become one wav file? It covers the batch path in `audiobook.py`.

## Problem

Long text cannot go through the model in one call. A failure would lose all work, and the model can loop on a bad chunk. The pipeline must split the work, reuse finished chunks, and join the audio in order.

## Response

```mermaid
flowchart LR
  input["Input text or Markdown"] --> normalize["normalize"]
  normalize --> spoken["expand_spoken_forms (optional)"]
  spoken --> chunks["split_chunks"]
  chunks --> cache{"chunk wav cached?"}
  cache -- yes --> read["read cached wav"]
  cache -- no --> generate["model.generate"]
  generate --> write["write chunk wav"]
  read --> concat["concatenate with pauses"]
  write --> concat
  concat --> output["output wav"]
```

## Evaluation

The cache branch explains why a rerun can resume. The split step explains why prosody does not span chunk boundaries. For the full design, see [audiobook-pipeline.md](../design/audiobook-pipeline.md). For the cache and precision choice, see [ADR-0003](../adr/0003-split-chunk-cache-and-8bit-default.md).

### Links

- Design document: [audiobook-pipeline.md](../design/audiobook-pipeline.md)
- Decision record: [ADR-0003](../adr/0003-split-chunk-cache-and-8bit-default.md)
