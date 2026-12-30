# Code review

A code review checks a change before it enters the main branch. It focuses on correctness, comprehension, security, and maintainability. Automated gates handle style and mechanical checks.

## Situation

Use this guide for pull requests and local changes that need a second look. The author supplies a goal, the changes, the evidence, and the risks. A reviewer reads the diff and the linked specification or decision record.

## Problem

Reviews become noisy when they repeat linter work. Shared chat history biases an AI reviewer. A review also cannot settle a new design question in a comment thread. The flow below keeps attention on correctness and risk.

## Response

### Flow

1. The author opens a small pull request with a goal, the changes, the evidence, and the risks.
2. Automated checks run.
3. A reviewer reads the diff and the linked specification or decision record.
4. The reviewer leaves comments or approves.
5. The author updates the change and supplies new evidence.
6. A human merges after the checks pass.

### What the reviewer checks

- Does the change meet the goal and the acceptance criteria?
- Do tests cover the new behaviour and the edge cases?
- Does the evidence match the commands that produced it?
- Does the code expose secrets, unsafe input handling, or new dependencies?
- Does the design fit the existing architecture and decisions?
- Are the documents, ADRs, and diagrams updated?
- Are text helpers still free of MLX imports and model calls?

The reviewer does not repeat work that a tool can do. Formatting, lint rules, and type errors belong to the gates.

### Review with AI assistance

An agent can review a diff, but it must work from a fresh context. Give the reviewer the diff, the specification, and the evidence. Do not give it the author's chat history.

Useful review prompt:

```text
Review this diff against the specification and the repository rules.
Report correctness, security, and missing-test problems.
Skip style comments that the linter already covers.
For each finding, cite the file and the line.
Do not approve the change.
```

A fresh agent finds some issues. It also finds problems that do not matter. Keep findings that affect correctness or maintenance. Do not add abstractions to satisfy a reviewer that must produce findings.

## Evaluation

### Limits

- No survey or controlled study in the sources consulted measures the quality of AI review. Use it as an extra check, not as the only review.
- A human remains responsible for the merge decision.
- A review is not a design debate. If the change requires a new design decision, stop and write a design document or an ADR.
