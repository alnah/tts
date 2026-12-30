# Refactoring and performance

Improve the code in small steps. Keep a refactor separate from a feature change.

## Situation

Use this guide when code works but needs cleanup, or when a measured bottleneck limits the product. Every change keeps the test suite green.

## Problem

Refactors can silently change behaviour. Optimizations can add complexity without improving the real bottleneck. A release without a rollback path also turns a small defect into an outage.

## Response

### Refactoring

- Separate a refactoring commit from a behaviour change.
- Keep the tests green after each step.
- Remove duplication, flatten nesting, and delete dead code.
- Inspect the diff when an assistant refactors code. Check that no edge case disappeared.
- Prefer a safe automated transformation when one exists: a language server rename, a codemod, or an AST tool.

### Performance

Measure before you change the code.

1. Define the bottleneck in a number: latency, throughput, memory, or cost.
2. Profile or benchmark the path.
3. Change the algorithm or the architecture first.
4. Measure again.

Common bottlenecks:

- network round trips and API calls
- N+1 database queries
- repeated calls to an LLM or external service
- missing indexes
- unnecessary allocations and copies
- work done inside a loop that can move outside it

Use batching, streaming, indexes, and caching before micro-optimization. Move invariants such as compiled regular expressions and HTTP clients outside the loop. Set a cache expiry and a cache key that you can explain.

### Tools

- Profilers and flame graphs.
- Benchmarks: `go test -bench`, `pytest-benchmark`, `hyperfine`.
- OpenTelemetry traces for network and service latency.
- AST tools and codemods such as `ast-grep`.

## Evaluation

### Release checks

- Measure deployment frequency, error rate, latency, and cost per request.
- Use a feature flag when a change needs a gradual release.
- Keep a tested rollback path.
- Record the result of a performance change in the pull request.
