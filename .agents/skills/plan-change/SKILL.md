---
name: plan-change
description: Frame a TTS change before coding. Use when starting a feature, writing a specification, creating a new decision record (ADR), planning a vertical slice, or checking design rules.
---

# Plan change

## When to use

Use this skill when a TTS feature needs a short brief, a choice is expensive to reverse, a design needs a plan before code, or a task touches more than one file or a public contract.

## Steps

1. Read `README.md`, `docs/spec.md`, the relevant ADR, and the design rules.
2. Write a one-page brief: problem, user workflow, scope inside and outside, edge cases, and definition of done. Put it in `docs/spec.md` or in a feature folder under `specs/`.
3. Write a design document from `docs/design/_template.md` when the trade-off is not obvious. List options and costs, including model precision, cache shape, and chunk rules.
4. Write an ADR from `docs/adr/_template.md` for each expensive-to-reverse choice.
5. Apply the rules in [principles.md](../../../../docs/design/principles.md).
6. Write a short plan for the task: steps, edge cases, and contracts. Keep it in the issue or the pull request.
7. Split the work into vertical slices. Each slice has a test and a visible result.
8. Stop when the plan contradicts an ADR or the specification.

## Checks

- [ ] Problem stated in user or workflow terms.
- [ ] Scope inside and outside written.
- [ ] Definition of done is testable.
- [ ] Expensive decisions recorded in an ADR.
- [ ] Unclear points listed as open questions.
