# Pipeline

Question: how does one input file become one wav file?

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

## Links

- Design document: [audiobook-pipeline.md](../design/audiobook-pipeline.md)
- Decision record: [ADR-0003](../adr/0003-split-chunk-cache-and-8bit-default.md)
