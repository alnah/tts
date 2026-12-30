---
name: implement-change
description: Implement an approved TTS change with the deterministic TDD phase gate. Use when writing code for a feature or bug fix, proving a red test, making green production changes, or refactoring existing functions without changing behavior. Do not use for documentation-only tasks.
---

# Implement change

## When to use

Use this skill when a specification, design, interfaces, and fake inputs are ready. Also use it when a feature needs one testable vertical slice, a bug fix needs a failing test before the code change, generated code needs review and integration, or functions need cleanup without changing behavior.

Return to planning when the problem, decision, or design is still open. Hand off to verification after the cycle. Do not load another skill unless the task moves to that phase.

## Steps

1. Read the task, acceptance criteria, relevant ADR, `docs/design/principles.md`, and the design document.
2. Keep pure text helpers free of MLX imports. Never allow temperature 0. Use a fake generator in tests that do not need a model.
3. Follow the phase rules in [tdd-gate.md](../../../docs/quality/tdd-gate.md). Start the guard:

```sh
scripts/tdd_gate.py start --feature <id> --tests '<glob>' --test-cmd '<focused test>' --check-cmd 'scripts/check.py'
```

4. Red: edit test files only. Run `scripts/tdd_gate.py red`. The gate rejects production edits, a passing test, and a missing test change. A human or a fresh test-only session must review the failure for high-risk changes.
5. Green: edit production files only. Keep interfaces and fake adapters as designed. Run `scripts/tdd_gate.py green`. The gate rejects test changes and keeps the repair loop bounded.
6. Refactor: improve names and structure without changing behaviour. Run `scripts/tdd_gate.py refactor`. Keep the refactor in a separate commit.
7. Run `scripts/tdd_gate.py review`. Hand off the review artifacts to a fresh session or a human.
8. Update documents, ADR, or diagram that the change makes stale.

## Checks

- [ ] Red proof exists and a human or fresh session reviewed the failure when needed.
- [ ] Test files did not change during green or refactor.
- [ ] Production files did not change during red.
- [ ] `scripts/check.py` passes.
- [ ] Refactor is a separate commit.
- [ ] No secret, token, or personal data in the diff.
- [ ] Pure text tests pass without MLX.
