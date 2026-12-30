# Mermaid diagram templates

## Batch pipeline flowchart

Use this pattern for the path from input text to output wav. The maintained view lives in [pipeline.md](pipeline.md).

```mermaid
flowchart LR
  input["Input"] --> prepare["prepare"]
  prepare --> chunks["split chunks"]
  chunks --> cache{"cached?"}
  cache -- yes --> concat["concatenate"]
  cache -- no --> generate["generate"]
  generate --> concat
  concat --> output["output wav"]
```

## Chunk synthesis sequence

Use this pattern when call order matters. The cache check happens before the model call.

```mermaid
sequenceDiagram
  participant CLI
  participant Cache
  participant Model
  CLI->>Cache: read chunk wav
  alt cached
    Cache-->>CLI: chunk audio
  else missing
    CLI->>Model: generate chunk
    Model-->>CLI: chunk audio
  end
```

## Update rule

Change the diagram in the same pull request as the code. If the diagram no longer matches the code, delete or rewrite it. Link it from its design document, ADR, or specification.
