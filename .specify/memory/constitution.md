# project-keel constitution

## Situation

This constitution governs the repository. It sets the rules for records, tests, gates, reviews, decisions, and secrets. Version 1.0.0 was ratified on 2026-12-21 and last amended on 2026-12-21.

## Problem

A repository loses its rules when process lives only in chat or in one vendor tool. Weak evidence lets work pass without tests. Stale documents, secrets, and unreviewed changes also create risk. The principles below prevent those failures.

## Response

### Core principles

#### Tool-independent records

The repository stores decisions, specifications, and rules as plain text. A tool or vendor change must not erase the record. The core repository names no programming language and no AI provider. Adapters hold tool-specific files.

#### Tests before code

Every behaviour change starts with a failing test or a clear reproduction. The change is complete when the test passes and the gate is green. A fix includes a regression test.

#### Deterministic gates

`scripts/check.py` and CI decide whether a change passes. Format, lint, typecheck, test, and build run through the same interface for every language. A model's statement that work is complete is not evidence.

#### Small, reviewed changes

Keep one intention per commit and pull request. A fresh reviewer reads the diff, the specification, and the evidence. A human approves the merge. An agent does not merge or deploy to production.

#### Decisions and documents stay current

Expensive-to-reverse decisions go to an ADR. Design trade-offs go to a design document. Code, tests, documents, ADRs, and diagrams change together. Update or remove stale documents.

#### Secrets and safety

No secret, token, private key, or personal data enters the repository, a prompt, a log, or a pull request. Generated code is untrusted input. Agents receive the smallest permission set they need.

### Additional constraints

- Keep the core free of language-specific commands and provider-specific files.
- Keep documents short and direct.
- Use the repository templates before you create a new format.

### Development workflow

1. Read the issue or specification.
2. Write or update the test.
3. Implement the smallest change.
4. Refactor.
5. Run `scripts/check.py` and record the output.
6. Update documents, ADRs, and diagrams.
7. Open a pull request. Ask for review.
8. Merge after the checks pass and a human approves.

## Evaluation

### Governance

An amendment requires a pull request, a stated reason, and a new version number. A conflict with a decision record stops the work until a maintainer decides. Record the decision in a new ADR.

**Version**: 1.0.0 | **Ratified**: 2026-12-21 | **Last Amended**: 2026-12-21
