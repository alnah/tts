# Documentation map

This folder holds project records. Each document has one owner and one purpose. Update a document in the same change that makes its subject change.

## Reading order

1. [Start a project](start.md): the six-phase flow from problem to production.
2. [Design documents](design/README.md) and [design rules](design/principles.md): trade-offs, types, and boundaries.
3. [Decision records](adr/README.md): choices that are expensive to reverse.
4. [Architecture diagrams](architecture/README.md): system structure and behaviour views.
5. Quality rules: [coding](quality/coding.md), [TDD gate](quality/tdd-gate.md), [testing](quality/testing.md), [review](quality/review.md), [security](quality/security.md), [improvement](quality/improvement.md), and [audit](quality/audit.md).
6. [Runbook](operations/runbook.md) and [postmortem](operations/postmortem.md): operations.
7. [AI workflow](agents/ai-workflow.md): rules for AI-assisted work.

Feature specifications live in [../specs/README.md](../specs/README.md). The project constitution lives in [../.specify/memory/constitution.md](../.specify/memory/constitution.md).

## Rules

- Use the existing folder convention before you add a new one.
- Update a document when its subject changes.
- Remove a document when it no longer describes the project. Git keeps the history.
- Use short headings and direct sentences.
- Run `scripts/check-doc-drift.sh <code_path> <doc_path>` when you change code that a document describes. The script reports `stale`, `current`, or `can't tell`. It does not prove that the document is correct.

## Documents

| Document | Purpose | Owner |
| --- | --- | --- |
| [start.md](start.md) | Six-phase guide from framing to production | @alnah |
| [spec.md](spec.md) | Project brief, goals, requirements, acceptance criteria | @alnah |
| [design/README.md](design/README.md) | When and how to write a design document | @alnah |
| [design/principles.md](design/principles.md) | Types, boundaries, pure functions, dependency injection | @alnah |
| [adr/README.md](adr/README.md) | How to write and maintain ADRs | @alnah |
| [architecture/README.md](architecture/README.md) | Diagram rules and templates | @alnah |
| [quality/coding.md](quality/coding.md) | Plan-first, naming, control flow, errors | @alnah |
| [quality/testing.md](quality/testing.md) | Test strategy and gates | @alnah |
| [quality/review.md](quality/review.md) | Review checklist | @alnah |
| [quality/security.md](quality/security.md) | Security rules | @alnah |
| [quality/improvement.md](quality/improvement.md) | Refactoring, performance, release checks | @alnah |
| [quality/audit.md](quality/audit.md) | Static audit guide for another repository | @alnah |
| [quality/tdd-gate.md](quality/tdd-gate.md) | Deterministic red, green, refactor phase gate | @alnah |
| [operations/repository-setup.md](operations/repository-setup.md) | GitHub settings: branch protection, labels, security, release | @alnah |
| [operations/runbook.md](operations/runbook.md) | Deploy, rollback, and incident steps | @alnah |
| [operations/postmortem.md](operations/postmortem.md) | Postmortem template | @alnah |
| [agents/ai-workflow.md](agents/ai-workflow.md) | Rules for AI-assisted work | @alnah |
| [agents/skill-evaluation.md](agents/skill-evaluation.md) | Skill selection and outcome checks | @alnah |
