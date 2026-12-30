# Refactoring and performance

Improve the code in small steps. Keep a refactor separate from a feature change.

## Situation

Use this guide when code works but needs cleanup, or when a measured bottleneck limits batch generation. Every change keeps the test suite green.

## Problem

Refactors can silently change behaviour. Optimizations can add complexity without improving the real bottleneck. Large outputs and long runs can also hide regressions in speed or memory.

## Response

### Refactoring

- Separate a refactoring commit from a behaviour change.
- Keep the tests green after each step.
- Remove duplication, flatten nesting, and delete dead code.
- Inspect the diff when an assistant refactors code. Check that no edge case disappeared.
- Prefer a safe automated transformation when one exists: a language server rename, a codemod, or an AST tool.

### Performance

Measure before you change the code.

1. Define the bottleneck in a number: RTF, peak memory, load time, or wall time.
2. Profile or benchmark the path with a fixed French sample.
3. Change the algorithm or the architecture first.
4. Measure again on the same machine and sample.

Common bottlenecks in this project:

- repeated model loads
- chunk size that is too small or too large
- duplicate chunk synthesis when the cache already has a valid wav
- repeated text normalisation or spoken-form expansion
- runaway chunks that hit the token cap
- unnecessary array copies during concatenation

Use batching, caching, and sentence-aligned chunks before micro-optimization. Keep cache keys and cache expiry easy to explain.

### Tools

- `scripts/check.py` and `scripts/test.py`.
- `scripts/eval_emails.py` for spoken-form checks.
- `/usr/bin/time -l` and Activity Monitor for peak memory on macOS.
- Small benchmark scripts under `.tdd/eval/` only.

## Evaluation

### Release checks

- Update `CHANGELOG.md` before a tag.
- Run `scripts/check.py` on the tagged commit.
- Keep a known good output wav and chunk cache path for rollback.
- Record before and after RTF and memory for performance changes.
