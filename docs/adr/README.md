# Decision records

An architecture decision record (ADR) captures one important decision, its context, and its consequences. It records the reason behind a choice so future readers do not have to guess.

## Situation

Use this folder for decisions that must survive beyond one discussion. Start with [0001-record-architecture-decisions.md](0001-record-architecture-decisions.md).

## Problem

Teams forget why they rejected an option. They also reopen settled choices without new facts. A record needs a narrow trigger, or the folder fills with trivial notes.

Write an ADR when a decision is expensive to reverse. Examples:

- A framework, library, or major dependency.
- A data model or database schema.
- An authentication or authorization approach.
- An API style or a cross-team interface.
- A build tool, hosting platform, or infrastructure.
- A rule that applies to every future change.

Do not write an ADR for a small, local, temporary choice.

## Response

### Convention

- Folder: `docs/adr/`
- File name: `NNNN-short-title.md`, for example `0002-use-postgresql.md`.
- Numbering: sequential, never reused.
- Language: Markdown.
- Template: [_template.md](_template.md).
- Start with [0001-record-architecture-decisions.md](0001-record-architecture-decisions.md).

### Status

Use one status from this list:

- Proposed
- Accepted
- Superseded by ADR-XXX
- Deprecated

Do not delete an old record. When a decision changes, write a new ADR and mark the old one as superseded. You can add a dated note to an existing record when new facts arrive. Do not rewrite the original context.

### Content

Every ADR states:

- the context and the forces at play;
- the decision;
- the alternatives and why they were rejected;
- the consequences, costs, and follow-up actions.

## Evaluation

### Fitness checks

A decision becomes a rule when a check enforces it. Add a test, a linter rule, or a pull-request guard when the decision must hold over time. See the fitness functions and pull-request guardrails in the [ADR repository](https://github.com/architecture-decision-record/architecture-decision-record).

### Review

Review a new ADR with the people who will implement or operate the decision. Record the accepted decision before the related pull request merges. Revisit accepted decisions after one month or when the context changes.
