---
name: verify-change
description: Verify a change and prepare a fresh review. Use when checking edge cases, coverage, or race behavior, debugging a failure, adding an evaluation for non-deterministic output, or reviewing a diff against the plan. Do not use for implementing a fix or writing production code.
---

# Verify change

## When to use

Use this skill when a behaviour change needs a test, a bug needs a reproduction, a feature calls an LLM, scrapes a page, or depends on an external service, or a pull request is ready for review.

## Steps

1. Read [testing.md](../../../docs/quality/testing.md) and [review.md](../../../docs/quality/review.md) before you start. For a bug fix, the implementation phase owns the failing test and code change through `scripts/tdd_gate.py`. Use this skill to verify the result, test edge cases, debug, and prepare the review.
2. Test the public boundary and the edge cases: `0`, `1`, `N`, empty, malformed input, and timeout.
3. Prefer a simple in-memory fake or a real fixture to a complex mock.
4. For non-deterministic output, add a golden dataset and an evaluation with a pass threshold.
5. For an integration path, use a real database or service in a container when the project supports it.
6. Run `scripts/check.py`. Keep the command and its output for the pull request.
7. Debug methodically: reproduce, isolate, state a hypothesis, prove it, then hand the fix to the implementation phase and keep the regression test.
8. Use `git bisect` to find the commit that introduced a regression.
9. For review, start a fresh session with the diff, the tests, the contracts, and the rules. Do not give it the author's chat history. Keep the review short and focused.
10. Do not accept an assistant fix without a failing test that passes after the fix.

## Checks

- [ ] Failing test exists for a bug fix.
- [ ] Edge cases covered.
- [ ] Evidence in the pull request.
- [ ] No swallowed error.
- [ ] Logs include a request or trace ID when relevant.
- [ ] Review focuses on design, behaviour, and security.
