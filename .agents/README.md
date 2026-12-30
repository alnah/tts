# Agent skills

This folder holds reusable procedures for coding agents. Skills follow an open format and work across agents that read `.agents/` or a linked skill directory. Keep procedures here instead of repeating them in prompts.

## Situation

### Layout

```
.agents/
  README.md
  skills/
    plan-change/
      SKILL.md
    implement-change/
      SKILL.md
    verify-change/
      SKILL.md
    deliver-change/
      SKILL.md
    write-docs/
      SKILL.md
    review-text/
      SKILL.md
```

## Problem

Repeated prompts drift from the repository rules. Loading every skill at once also fills the context with tasks that do not apply. The rules below keep each procedure small and current.

### Rules

1. One skill per task or decision.
2. The skill states when to use it, the steps, and the checks.
3. Link to repository rules instead of copying them.
4. Version the skill with the repository. Review it when the related process changes.
5. Do not put secrets, personal paths, or agent-specific settings in a skill.
6. Load one skill file only. Never read every skill or a wildcard list.

## Response

### Order

Use the skill that matches the current task in this local TTS repository.

| Moment | Skill | Trigger |
| --- | --- | --- |
| Frame, design, plan | `plan-change` | New TTS feature, new ADR, chunking or evaluation trade-off, task plan |
| Implement | `implement-change` | Approved plan, tests, red, green, refactor, or a behavior-preserving refactor |
| When a decision or document changes | `write-docs` | ADR update, design document, README, specification, changelog, stale document |
| Test, debug, review | `verify-change` | Behaviour change, bug, spoken-form evaluation, fresh pull request review |
| Refactor, measure, release | `deliver-change` | RTF or memory bottleneck, release note, rollback, postmortem |
| Before a documentation pull request or after a large generated edit | `review-text` | Text, typography, AI-writing review |

The skills cover different moments. `write-docs` and `review-text` are cross-cutting: use them when their trigger appears, at any point.

### Use

Read the skill file before the task. Follow its checks. Report any gap between the skill and the repository rules. The `description` field in each `SKILL.md` states when an agent should load it. Load only the matching skill. Do not read every skill, use wildcard reads, or follow skill names into other files unless the task moves to that phase.

## Evaluation

Run [skill evaluation](../docs/agents/skill-evaluation.md) after a name, description, or workflow change. Keep every catalog entry matched to a folder under `.agents/skills/`.
