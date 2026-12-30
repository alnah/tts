# Mermaid diagram templates

Copy a template and keep only the elements that answer your question. Delete the rest.

## Situation

Use a template when a diagram needs to answer one question. Existing views live in [pipeline.md](pipeline.md). For rules and diagram lifetimes, see [README.md](README.md).

## Problem

A copied template can keep irrelevant elements and hide the answer. Start from the question, then remove every element that does not support it.

## Response

### Pipeline flowchart

Question: which steps turn an input file into an output wav file?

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

### Call sequence

Question: which calls happen, in which order?

```mermaid
sequenceDiagram
  participant CLI
  participant Cache
  participant Model
  CLI->>Cache: read chunk
  alt cached
    Cache-->>CLI: chunk audio
  else missing
    CLI->>Model: generate chunk
    Model-->>CLI: chunk audio
  end
```

## Evaluation

### Update rule

Change the diagram in the same pull request as the code. If the diagram no longer answers a question, delete it. Keep one question per diagram and link the diagram from its design document, ADR, or specification.
