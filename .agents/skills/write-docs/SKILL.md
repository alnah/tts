---
name: write-docs
description: Write and audit design documents, README files, specifications, changelogs, and updates to existing decision records. Use when documenting a new option, a public API or user-visible behavior change, an existing decision record update, or a document may no longer match the code. Do not use for new decision records or incident postmortems.
---

# Write docs

## When to use

Use this skill when:

- A public API or user-visible behaviour changes.
- A new feature needs a specification.
- An existing decision record needs an update.
- A reader finds two documents that disagree.
- A document may describe old code.

Do not use this skill for a new decision record, obvious code, commented-out code, an incident postmortem, or a throwaway prototype.

## Steps

1. Read [docs/README.md](../../../docs/README.md) and the existing convention in the repository: folder, file names, headings, and template. Follow it before the defaults in this file. For a documentation-only task, do not edit production code, load another skill, or list and read other skill files. Run `scripts/check-text.sh` for text checks.
2. Decide the record type:
   - New decision record: start the planning phase and follow [docs/adr/README.md](../../../docs/adr/README.md).
   - Existing decision record update: edit the ADR in `docs/adr/`.
   - Trade-offs before code: design document in `docs/design/`.
   - Feature behaviour: specification in `specs/`.
   - User-visible change: changelog entry.
3. Write the context, the decision or proposal, the alternatives, and the consequences. Do not invent facts. Mark unknowns as open questions.
4. Update the README, API notes, or gotchas that the change makes stale.
5. Check documentation drift:

```sh
scripts/check-doc-drift.sh <code_path> <doc_path>
```

Report `can't tell` as uncertain. Do not report it as current.

6. Append changelog entries. Do not rewrite past entries.
7. Verify the checklist.

## Rules

- Document why the code exists.
- Use one ADR per decision. Do not rewrite an old decision. Write a new one and mark the old one superseded.
- Keep a design document short. List the options and the trade-offs.
- Keep comments for the reason. Describe the obvious with code.
- Use the same word for the same concept.
- Do not claim that a document is current when the history cannot prove it.

## Checks

- [ ] ADRs exist for expensive-to-reverse decisions.
- [ ] README states how to run, test, and build the project.
- [ ] Public APIs have types or contracts.
- [ ] Gotchas are documented where they occur.
- [ ] No commented-out code or stale TODO remains.
- [ ] The changelog appends new entries.
- [ ] A document with uncertain history is reported as `can't tell`.
- [ ] No sentence claims more than the sources support.
