# Design documents

A design document explains a design before the team writes the code. It records the problem, the constraints, the options, and the trade-offs. Keep the reasoning in the design document and the choice in the ADR.

## Situation

Use a design document when the design needs review before implementation. Start from [_template.md](_template.md). Related decisions belong in [../adr/README.md](../adr/README.md).

## Problem

Skipping design review hides trade-offs until code exists. Very long documents also slow review and lose the main point.

Write a design document when:

- The solution is not obvious.
- Two or more options are reasonable.
- The change affects a public API, a data model, or a cross-team interface.
- The team needs a review before the work starts.

Do not write one when the change is small and the choice is obvious.

## Response

### Length

- 1 to 3 pages for a small change.
- 10 to 20 pages for a large system.

Keep the document short enough for a busy reviewer. Split a larger problem into smaller documents.

### Rules

1. Write the document before you start the implementation.
2. State the context, the goals, and the non-goals.
3. List the options that you considered and their trade-offs.
4. Define the module map, interfaces, contracts, and fake inputs before implementation.
5. Ask reviewers to comment on the document.
6. Record each expensive-to-reverse choice in an ADR.
7. Update the document when implementation teaches you something new.
8. Remove the document when it no longer describes the system.

### Template

Use [_template.md](_template.md).

## Evaluation

### Review

A design review happens before the code review. The reviewer checks the problem, the constraints, the alternatives, and the risks. Use the document comments for the debate. Keep the code review for the code.
