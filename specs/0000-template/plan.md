# Implementation plan: [Feature name]

| Field | Value |
| --- | --- |
| Branch | `[NNN-feature-name]` |
| Date | [YYYY-MM-DD] |
| Specification | [./spec.md] |

## Situation

### Summary

[State the primary TTS requirement and the chosen technical approach.]

### Technical context

- **Language and version**: Python 3.13
- **Dependencies**: [Package and version]
- **Storage**: [Files, cache, or none]
- **Testing**: [pytest command and markers]
- **Target platform**: [Apple Silicon, CPU-only, or both]
- **Performance goals**: [RTF, memory, or none]
- **Constraints**: [Limit or rule]
- **Scale and scope**: [Size of the change]

## Problem

### Repository checks

Confirm that the plan follows the repository rules. State any exception and why the simpler option fails.

- Pure text helpers stay free of MLX imports: [Pass or exception]
- Tests before code: [Pass or exception]
- Deterministic gates: [Pass or exception]
- Small, reviewed changes: [Pass or exception]
- Decisions and documents stay current: [Pass or exception]
- Secrets and safety: [Pass or exception]

### Complexity tracking

List any added complexity and the simpler option that was rejected.

| Complexity | Why it is needed | Simpler option rejected |
| --- | --- | --- |
| [Item] | [Reason] | [Option] |

## Response

### Project structure

Describe the files and folders that change.

```text
[path]  [purpose]
```

### Phases

1. Research: [Questions and sources.]
2. Design: [Interfaces, data model, and contracts.]
3. Tasks: [Link to tasks.md.]
4. Implementation: [Order of work.]

## Evaluation

### Convergence

[Checks, evidence, and remaining gaps. Record follow-up work when a gap stays open.]
