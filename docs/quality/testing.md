# Testing

Tests form the deterministic gate of the repository. They describe the expected behaviour and catch regressions when the code changes. Write tests alongside the code.

## Situation

Use this guide for changes to text helpers, chunk planning, synthesis helpers, and evaluation code. Tests run locally through `scripts/test.py` and `scripts/check.py`. CI runs `scripts/check.py` on every pull request.

The test suite uses pytest. Pure tests run on Linux without MLX. Model tests stay local on Apple Silicon.

## Problem

Tests can pass while missing edge cases or checking implementation details. Slow or flaky tests weaken the gate. Non-deterministic model output needs a different check from a fixed unit test. A coverage number alone does not show whether assertions are useful.

## Response

### Strategy

1. Write example tests for each behaviour.
2. Write property tests for invariants that must hold across many inputs.
3. Use few integration tests. Each integration test should cover one complete user path.
4. Add a regression test for every bug fix.
5. Add a fixture or a test when rendered output changes.

### Test-driven loop

1. Write a failing test for the next behaviour.
2. Run it and confirm the failure.
3. Write the smallest code that passes.
4. Refactor while the tests stay green.
5. Run `scripts/check.py`.

### Test sizes

| Size | Speed | Allowed to do | Use for |
| --- | --- | --- | --- |
| Small | Fast | Run in one process, use no network or model | Most unit tests |
| Medium | Slower | Use local fixtures or temporary files | Component and contract tests |
| Large | Slowest | Load a local MLX model or run audio checks | Manual model and ASR checks |

Most tests should be small. Keep model tests marked `model` or `slow` so the default suite stays portable.

### Edge cases

Test the public boundary with these cases when they apply:

- `0`, `1`, and `N` values
- empty input
- malformed input
- phone, postal code, email, and decimal forms
- accented and ASCII French text
- paragraph breaks and chunk hard limits

### Fakes and fixtures

Use a simple in-memory fake or a real fixture before a complex mock. A mock that records every call couples the test to implementation details. The synthesis tests use a fake generator that returns a fixed float array. Keep sample text in `samples/` and reference metadata in `ref/*.txt`.

### Non-deterministic output

For model output, keep a golden dataset and an evaluation. `scripts/eval_emails.py` checks spoken forms in `evals/emails.jsonl`. Define a pass threshold and compare results over time. Keep unit tests deterministic.

### Gates

- `scripts/test.py` runs the test suite.
- `scripts/check.py` runs every gate in order.
- CI runs `scripts/check.py` on every pull request.
- Fast tests run before merge. Model and ASR checks are manual or marked.
- Do not add a gate that fails for a known flaky test without a plan to fix it.

### Debugging

Write a failing test that reproduces the bug. Reproduce, isolate, state a hypothesis, prove it, fix the cause, and keep the test. Use `git bisect` to find the commit that introduced a regression.

Use logs with a chunk or trace ID when useful. Remove secrets and personal data from logs.

### Coverage and mutation

Coverage shows which lines ran. It does not show whether the assertions are useful. Use coverage to find missing paths. Do not set a coverage target without a reason. Mutation testing can check the strength of the tests when the suite is stable.

### Default quality settings

- Coverage: no fixed threshold at the start. Review uncovered paths in each change.
- Mutation testing: add it for critical text rules when the suite is stable.
- Model tests: keep them separate and local.

### TDD phase gate

Use `scripts/tdd_gate.py` and [tdd-gate.md](tdd-gate.md) to lock red, green, and refactor around one implementation session. The gate checks file paths, test hashes, and command exit codes.

## Evaluation

### Evidence

For a behaviour change, put the command and its output in the pull request:

```text
scripts/test.py
```

A statement that tests pass is not evidence.
