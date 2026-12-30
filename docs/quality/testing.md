# Testing

Tests form the deterministic gate of the repository. They describe the expected behaviour and catch regressions when the code changes. Write tests alongside the code.

## Situation

Use this guide for new features, bug fixes, and changes to rendered output. Tests run locally through `scripts/test.py` and `scripts/check.py`. CI runs `scripts/check.py` on every pull request.

## Problem

Tests can pass while missing edge cases or checking implementation details. Slow or flaky tests weaken the gate. Non-deterministic output needs a different check from a fixed unit test. A coverage number alone does not show whether the assertions are useful.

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
| Small | Fast | Run in one process, use no network | Most unit tests |
| Medium | Slower | Use threads or localhost | Component and contract tests |
| Large | Slowest | Use external services or real infrastructure | Critical end-to-end flows |

Most tests should be small. Google uses a target mix of about 80% unit tests and 20% broader tests. Treat the mix as a heuristic.

### Edge cases

Test the public boundary with these cases when they apply:

- `0`, `1`, and `N` values
- empty input
- malformed input
- timeout and retry
- duplicate or out-of-order events

### Fakes and fixtures

Use a simple in-memory fake or a real fixture before a complex mock. A mock that records every call couples the test to implementation details. Use a real dependency or container when the integration path matters. Examples: Testcontainers for a database or service, and SQLite in memory for a small local store.

### Non-deterministic output

For LLM calls, scraping, or external APIs, add a golden dataset and an evaluation. Define a pass threshold and compare the result over time. Keep the dataset under version control. Keep unit tests deterministic.

### Properties

Use property-based tests when the input domain is large. A property test describes a rule and generates inputs, including edge cases. Examples of libraries:

- Python: Hypothesis
- JavaScript and TypeScript: fast-check
- Rust: proptest

### Fixtures

- Store input data in fixtures, not in string lists inside a test file.
- Name the fixture after the behaviour it covers.
- One fixture must not hide another. If two paths flatten to the same name, rename one.
- Keep large visual baselines out of the unit suite.

### Gates

- `scripts/test.py` runs the test suite.
- `scripts/check.py` runs every gate in order.
- CI runs `scripts/check.py` on every pull request.
- Fast tests run before merge. Slow tests run after merge or on a schedule. A failing test must be fixed or disabled with a linked issue.
- Do not add a gate that fails for a known flaky test without a plan to fix it.

### Security and memory checks

Add sanitizers or fuzzing when the language supports them and the code handles untrusted input or manual memory management. Example: AddressSanitizer detects out-of-bounds access and use-after-free in C and C++ code.

### Debugging

Write a failing test that reproduces the bug. Reproduce, isolate, state a hypothesis, prove it, fix the cause, and keep the test. Use `git bisect` to find the commit that introduced a regression.

Use structured logs with a request or trace ID. Add OpenTelemetry traces for distributed flows and an error tracker such as Sentry for exceptions. Remove secrets and personal data from logs.

### Coverage and mutation

Coverage shows which lines ran. It does not show whether the assertions are useful. Use coverage to find missing paths. Do not set a coverage target without a reason. Mutation testing can check the strength of the tests. Add it when the suite is stable.

### Default quality settings

- Coverage: no fixed threshold at the start. Review uncovered paths in each change.
- Mutation testing: add it for critical business rules when the suite is stable.
- Sanitizers and fuzzing: add them for memory-unsafe code and untrusted input.
- Slow tests: run them on a schedule or after merge, not on every commit.

### TDD phase gate

Use `scripts/tdd_gate.py` and [tdd-gate.md](tdd-gate.md) to lock red, green, and refactor around one implementation session. The gate checks file paths, test hashes, and command exit codes.

## Evaluation

### Evidence

For a behaviour change, put the command and its output in the pull request:

```text
scripts/test.py
```

A statement that tests pass is not evidence.
