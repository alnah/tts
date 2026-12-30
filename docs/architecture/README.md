# Architecture diagrams

A diagram helps a reader answer one question about the system. Keep each diagram small, version it with the code, and remove it when it stops being true.

## Situation

Use this folder for architecture views that support the code, a design document, an ADR, or a specification. The code and tests remain the source of truth.

## Problem

Large diagrams hide the answer. Stale diagrams mislead readers. Diagrams can also leak secrets or personal data when they copy production names. The rules below keep each view useful and safe.

## Response

### Rules

1. Use one diagram for one question.
2. Put diagrams in this folder. Use Mermaid so they render in Markdown.
3. Prefer C4 for system structure. Use `C4Context` and `C4Container`.
4. Use `classDiagram` for a small domain model. Do not draw the full class tree.
5. Use `stateDiagram-v2` for states and forbidden transitions.
6. Use `sequenceDiagram` for call order, timeouts, and protocols.
7. Update a diagram in the same change that changes the structure or behaviour.
8. Remove a diagram that no longer answers a question.
9. Name a diagram file in lowercase kebab-case. Link it from the design document, ADR, or specification it supports.
10. Add `accTitle` and `accDescr` when the Mermaid diagram type supports them.
11. Use only syntax that the team renderer supports. Check the pinned Mermaid version before you use beta or `develop` features.
12. Do not put secrets, personal data, real customer names, internal hostnames, or credentials in a diagram. Use generic names.
13. Generate a diagram from code when the source exists. Never edit generated output by hand.
14. Keep the diagram small. Split it when a reader cannot explain it in one minute.

### Diagram types

| Question | Diagram | Lifetime |
| --- | --- | --- |
| Who uses the system, and which systems does it call? | `C4Context` | Stable |
| Which services, applications, or stores make up the system? | `C4Container` | Stable |
| Which classes and relations define a key domain area? | `classDiagram` | Targeted |
| Which states exist, and which transitions are allowed? | `stateDiagram-v2` | Near the code |
| Which calls happen, in which order, and with which timeouts? | `sequenceDiagram` | Near the code |
| Which process or decision flow applies? | `flowchart` | Temporary |

Templates are in [diagrams.md](diagrams.md). For other diagram types, see the [Mermaid documentation](https://mermaid.js.org/intro/).

## Evaluation

### Limits

- Mermaid renders diagrams in Markdown preview and in GitHub or GitLab. It is not a complete UML tool. Use only the diagram types that answer the question.
- The code and tests remain the source of truth. A diagram that disagrees with the code is stale.
- A diagram is not a decision record. Link the ADR from the diagram when a decision explains the structure.
