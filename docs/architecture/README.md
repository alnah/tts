# Architecture diagrams

A diagram helps a reader answer one question about the system. Keep each diagram small, version it with the code, and remove it when it stops being true.

## Situation

Use this folder for architecture views that support the code, a design document, an ADR, or a specification. The code and tests remain the source of truth.

## Problem

Large diagrams hide the answer. Stale diagrams mislead readers. Diagrams can also leak local paths or personal data when they copy private names.

## Response

### Rules

1. Use one diagram for one question.
2. Put diagrams in this folder. Use Mermaid so they render in Markdown.
3. Use `flowchart` for the batch pipeline and data flow.
4. Use `sequenceDiagram` when call order or a timeout matters.
5. Update a diagram in the same change that changes the structure or behaviour.
6. Remove a diagram that no longer answers a question.
7. Name a diagram file in lowercase kebab-case. Link it from the design document, ADR, or specification it supports.
8. Do not put secrets, personal data, local user paths, or private hostnames in a diagram. Use generic names.
9. Generate a diagram from code when the source exists. Never edit generated output by hand.
10. Keep the diagram small. Split it when a reader cannot explain it in one minute.

### Diagram types

| Question | Diagram | Lifetime |
| --- | --- | --- |
| Which steps turn an input file into a wav file? | `flowchart` | Near the design |
| Which calls happen, in which order? | `sequenceDiagram` | Near the code |

Templates are in [diagrams.md](diagrams.md). For other diagram types, see the [Mermaid documentation](https://mermaid.js.org/intro/).

## Evaluation

### Limits

- Mermaid renders diagrams in Markdown preview and in GitHub. It is not a complete UML tool.
- The code and tests remain the source of truth. A diagram that disagrees with the code is stale.
- A diagram is not a decision record. Link the ADR from the diagram when a decision explains the structure.
