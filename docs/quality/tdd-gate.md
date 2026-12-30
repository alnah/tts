# TDD phase gate

`scripts/tdd_gate.py` enforces the red, green, and refactor phases around one implementation session. The model can make mistakes. The gate checks the files, hashes, and command results.

## Situation

The harness needs a clean working tree and a commit. It tracks state in `.tdd/`, which is ignored by Git. Start one session for one feature or bug fix.

## Problem

An agent can edit tests during green, call a compile error a red test, or approve its own work. File hashes and phase commands catch those mistakes. They do not prove that a test is meaningful, so the gate also needs review and isolation.

## Response

### Setup

```sh
scripts/tdd_gate.py start --feature <id> --tests '<glob>' --test-cmd '<focused test command>' --check-cmd 'scripts/check.py'
```

Example:

```sh
scripts/tdd_gate.py start --feature order-total --tests 'tests/**' --test-cmd 'pytest tests/test_total.py' --check-cmd 'scripts/check.py'
```

Use `--tests` more than once for several patterns. Use `--red-failure-regex` when the test runner needs a specific failure marker, so a compile error does not count as red. `--max-attempts` defaults to 3.

### Phase rules

| Phase | Command | Allowed changes | Gate |
| --- | --- | --- | --- |
| Red | `scripts/tdd_gate.py red` | Test files only | At least one test changed; focused test exits non-zero; no production file changed |
| Green | `scripts/tdd_gate.py green` | Production files only | Test hashes match the red snapshot; focused test passes; `scripts/check.py` passes; attempts bounded |
| Refactor | `scripts/tdd_gate.py refactor` | Production files only | Test hashes match; `scripts/check.py` passes; no new behaviour |
| Review | `scripts/tdd_gate.py review` | Read only | Writes `.tdd/evidence/review.md` and `review.diff` for a fresh session |

`scripts/tdd_gate.py status` prints the phase, base commit, attempts, and changed files.

### Red test quality

A non-zero exit is not enough. A syntax error or an import error is not a red test. Set `--red-failure-regex` for the test runner failure text, or ask a human to read the failure before the green phase.

For business rules, security, and bug fixes, a human or a fresh test-only session reviews the red test. The author of the implementation does not approve its own test.

### Isolation

`scripts/tdd_gate.py` checks `git diff --name-only` and test file hashes. It does not prevent an agent from editing a file and reverting it. Add these layers:

- Deny or read-only rules for test paths during green and refactor in the agent permissions.
- Sandbox or container with test files mounted read-only for untrusted agents.
- Pre-commit and pre-push hooks for fast local checks. `git commit --no-verify` bypasses them.
- CI and branch protection as the final remote gate, when the plan allows it.

## Evaluation

### Fresh review

After `refactor`, start a new session. Give it `.tdd/evidence/review.md`, `.tdd/evidence/review.diff`, the tests, the contracts, and the repository rules. Do not give it the author's chat history. The reviewer reports findings. A human decides and merges.

### Limits

- The gate knows test paths only from `--tests` patterns. Configure them per stack.
- The gate records local evidence in `.tdd/evidence/`. Do not commit it if logs may contain secrets.
- The gate cannot prove that a test is meaningful. Human review, mutation testing, or adversarial checks remain necessary.
