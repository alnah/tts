---
description: "Task list template for TTS feature implementation"
---

# Tasks: [Feature name]

**Input**: [spec.md], [plan.md], and supporting documents in this folder.

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, and `contracts/` when they apply.

## Situation

### Format

`[ID] [P?] [Story] Description`

- `[P]`: the task can run in parallel because it changes different files and has no dependency.
- `[Story]`: the user story that the task serves, for example `US1`.

Include exact file paths in each task. Keep each task small enough to verify.

## Problem

A task without a file path or a test fails review. Large tasks hide progress and make partial work hard to check. A missing dependency also blocks parallel work. Keep each item tied to one file and one outcome.

## Response

### Phase 1: Setup

- [ ] T001 [Setup task with file path.]
- [ ] T002 [Setup task with file path.]

### Phase 2: Foundational work

- [ ] T003 [Shared task with file path.]
- [ ] T004 [P] [Shared task with file path.]

### Phase 3: User story 1

Goal: [Outcome of the story.]

Independent test: [How to verify the story alone.]

- [ ] T005 [P] [US1] [Task with file path.]
- [ ] T006 [US1] [Task with file path.]

### Phase 4: User story 2

Goal: [Outcome of the story.]

Independent test: [How to verify the story alone.]

- [ ] T007 [P] [US2] [Task with file path.]

### Phase 5: Finishing work

- [ ] T008 [Documentation, review, and convergence task.]

## Evaluation

### Dependencies and parallel work

- [Task dependency.]
- [Task that can run in parallel.]

### Implementation strategy

1. Complete setup and foundational work.
2. Deliver user story 1 as the minimum useful slice.
3. Add user story 2.
4. Finish documentation, review, and convergence.

### Notes

- Add tests for each user story when the specification requires them.
- Do not add tests that the specification does not require unless the code covers a risky path.
- Run `scripts/check.py` before you mark a task complete.
