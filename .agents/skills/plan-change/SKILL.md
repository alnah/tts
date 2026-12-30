---
name: plan-change
description: Frame a change before coding. Use when starting a project or feature, writing a specification, creating a new decision record (ADR), planning a vertical slice, or checking design rules.
---

# Plan change

## When to use

Use this skill when:

- A project or feature needs a one-page brief.
- A choice is expensive to reverse.
- A design needs a short plan before code.
- A task touches more than one file or a public contract.

## Steps

1. Read `README.md`, `docs/spec.md`, the relevant ADR, and the constitution if present.
2. Write a one-page brief: problem, users, scope inside and outside, edge cases, and definition of done. Put it in `docs/spec.md` or in a feature folder under `specs/`.
3. Write a design document from `docs/design/_template.md` when the trade-off is not obvious. List options and costs.
4. Write an ADR from `docs/adr/_template.md` for each expensive-to-reverse choice.
5. Apply the rules in [principles.md](../../../docs/design/principles.md).
6. Write a short plan for the task: steps, edge cases, and contracts. Keep it in the issue or the pull request.
7. Split the work into vertical slices. Each slice has a test and a visible result.
8. Stop when the plan contradicts the constitution, an ADR, or the specification.

## Checks

- [ ] Problem stated in business terms.
- [ ] Scope inside and outside written.
- [ ] Definition of done is testable.
- [ ] Expensive decisions recorded in an ADR.
- [ ] Unclear points listed as open questions.
