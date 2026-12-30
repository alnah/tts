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

The feature number is sequential. Use a short kebab-case name. Start from [0000-template](0000-template/).

## Problem

A feature can drift from the project goals when the specification mixes problem and implementation. Unclear steps also leave open gaps before implementation. The flow and rules below keep each feature bounded and reviewable.

## Response

### Flow

1. Specify the feature: `/speckit-specify`
2. Clarify open points: `/speckit-clarify`
3. Write the implementation plan: `/speckit-plan`
4. Split the work into tasks: `/speckit-tasks`
5. Check consistency: `/speckit-analyze`
6. Implement: `/speckit-implement`
7. Check remaining gaps: `/speckit-converge`

Run one step at a time. Review the result before you continue. Use the command syntax of your agent integration.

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

A feature is ready for implementation when the reviewer accepts `spec.md`, `plan.md`, and `tasks.md`. A feature is complete when `scripts/check.py` is green, the convergence report shows no open gap, and a human approves the pull request.
