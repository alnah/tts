---
name: verify-change
description: Verify a TTS change and prepare a fresh review. Use when checking edge cases, coverage, or race behavior, debugging a failure, adding an evaluation for non-deterministic audio output, or reviewing a diff against the plan. Do not use for implementing a fix or writing production code.
---

# Verify change

## When to use

Use this skill when a behaviour change needs a test, a bug needs a reproduction, a feature changes text normalisation or model output, or a pull request is ready for review.

## Steps

1. Read [testing.md](../../../docs/quality/testing.md) and [review.md](../../../docs/quality/review.md) before you start. For a bug fix, the implementation phase owns the failing test and code change through `scripts/tdd_gate.py`. Use this skill to verify the result, test edge cases, debug, and prepare the review.
2. Test the public boundary and edge cases: `0`, `1`, `N`, empty input, malformed input, phone and postal forms, accented text, paragraph breaks, and chunk limits.
3. Prefer a simple in-memory fake or a real fixture to a complex mock.
4. For model output, add a golden dataset entry and an evaluation threshold. Run `scripts/eval_emails.py` or `scripts/eval_emails.py --audio` when the local model is available.
5. Keep model tests marked `model` or `slow` so pure tests run on any platform.
6. Run `scripts/check.py`. Keep the command and its output for the pull request.
7. Debug methodically: reproduce, isolate, state a hypothesis, prove it, then hand the fix to the implementation phase and keep the regression test.
8. Use `git bisect` to find the commit that introduced a regression.
9. For review, start a fresh session with the diff, the tests, the contracts, and the rules. Do not give it the author's chat history.
10. Do not accept an assistant fix without a failing test that passes after the fix.

## Checks

- [ ] Failing test exists for a bug fix.
- [ ] Edge cases covered.
- [ ] Evidence in the pull request.
- [ ] No swallowed error.
- [ ] Logs include a chunk or trace ID when relevant.
- [ ] Review focuses on design, text behavior, and security.
