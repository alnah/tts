# Feature specifications

This folder holds one directory per feature. Each feature directory holds the specification, the plan, the tasks, and the supporting research.

## Situation

Start from [0000-template](0000-template/). `docs/spec.md` holds the project goals. `specs/` holds each feature change.

### Folder layout

```
specs/
  NNN-feature-name/
    spec.md
    plan.md
    tasks.md
    research.md
    data-model.md
    contracts/
    checklists/
```

The feature number is sequential. Use a short kebab-case name.

## Problem

A feature can drift from the project goals when the specification mixes problem and implementation. Unclear steps also leave open gaps before implementation. The flow and rules below keep each feature bounded and reviewable.

## Response

### Flow

1. Write `spec.md`: problem, user stories, requirements, and success criteria.
2. Resolve open points in `spec.md`.
3. Write `plan.md`: technical context, structure, phases, and repository checks.
4. Split the work into ordered tasks in `tasks.md`.
5. Check that the specification, plan, and tasks agree.
6. Implement one task at a time with tests.
7. Check remaining gaps and update the documents.

### Files

| File | Contents |
| --- | --- |
| `spec.md` | User scenarios, requirements, success criteria, assumptions |
| `plan.md` | Technical context, structure, phases, checks |
| `tasks.md` | Ordered tasks grouped by user story |
| `research.md` | Technical questions and decisions |
| `data-model.md` | Entities, fields, and relations |
| `contracts/` | Public interfaces and schemas |
| `checklists/` | Review checklists for this feature |

### Rules

- The specification states the problem and the expected outcome. It does not choose the implementation.
- The plan must pass the repository checks. A violation needs a written justification.
- Tests are required when the specification requires them. The template lists tests as optional.
- The codebase remains the context for existing behaviour. A feature specification describes only the change.
- A change that contradicts an ADR stops until a maintainer decides.
- `docs/spec.md` holds the project goals. `specs/` holds each feature change.

## Evaluation

### Status

A feature is ready for implementation when the reviewer accepts `spec.md`, `plan.md`, and `tasks.md`. A feature is complete when `scripts/check.py` is green and a human approves the pull request.
