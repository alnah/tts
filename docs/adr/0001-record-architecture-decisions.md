# ADR-0001: Record architecture decisions

| Field | Value |
| --- | --- |
| Status | Accepted |
| Date | 2026-12-21 |
| Deciders | Repository maintainers |

## Context

The repository needs to keep the reason behind important technical choices. A new contributor or an AI agent must be able to find why a choice exists and which options were rejected. Chat history and code comments do not provide a stable record.

## Decision

Use short Markdown architecture decision records in `docs/adr/`. Each record follows the template in `_template.md`. Records are numbered, never deleted, and replaced by a new record when the decision changes.

## Alternatives considered

| Alternative | Benefits | Drawbacks | Reason rejected |
| --- | --- | --- | --- |
| Single architecture document | One file to read | Large, stale, hard to review | One change touches many decisions |
| Wiki pages | Easy editing | Separate from the code and review flow | History and review diverge from the code |
| No written record | No writing cost | Decisions repeat and context disappears | The repository loses the reason behind choices |

## Consequences

- Every expensive-to-reverse decision needs a short record.
- A reviewer can read the context with the pull request.
- The team must keep the records small and current.
- A record that no longer applies is marked as superseded.

## Links

- Template: `_template.md`
- Convention: `README.md`
