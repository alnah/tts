# Start a project

This guide follows a project from the first idea to production. Each phase links to the rule document and the tool to use. Read the guide before you write code. Return to it at the start of each phase. For the skill order, see [.agents/README.md](../.agents/README.md#order).

## Phase 1: Frame the problem

State the problem in business terms before you choose a technical solution. Match the preparation effort to the risk. A throwaway prototype needs less work than a critical product.

1. Fill [spec.md](spec.md): goal, users, scope inside and outside, critical edge cases, and definition of done.
2. Record expensive-to-reverse choices in [adr/](adr/README.md): core data model, security boundaries, public API contracts, hosting, and compliance.
3. Validate a risky business or technical assumption with a short throwaway prototype.
4. Ask a fresh reader or an assistant to challenge the specification. Look for gaps and contradictions.

Tools: Markdown in Git, Mermaid diagrams, and an AI assistant in review mode.

## Phase 2: Build the foundations

Make the repeatable checks automatic before the first feature.

1. Choose a stack adapter in [adapters/](../adapters/README.md). Copy its scripts into `bin/` and install its tools.
2. Run `bin/check`. Keep it green from the first commit.
3. Set the formatter, linter, and strict type checks in the adapter.
4. Write [AGENTS.md](../AGENTS.md) with only what the tools cannot infer: architecture conventions, library choices, test and build commands, and explicit bans.
5. Keep a blocking CI workflow and protect `main` when the plan allows it. See [repository-setup.md](operations/repository-setup.md).
6. Use `justfile` or the `bin/` commands as the single entry point.
7. Keep secrets in environment variables. Commit `.env.example`, never `.env`.
8. Use Docker or Compose for local dependencies and integration tests. See [runbook.md](operations/runbook.md).

## Phase 3: Design the structure

Reduce complexity with clear boundaries.

1. Model data with named types, tagged unions, immutable values, and explicit units. See [principles.md](design/principles.md).
2. Parse untrusted input at the boundary: HTTP, CLI, files, environment, database rows, external APIs, and LLM output.
3. Keep business rules in pure functions. Pass dependencies as arguments instead of using globals or singletons.
4. Put likely-to-change parts behind a small interface: external API, LLM provider, database, parser, or extractor.
5. Prefer composition over inheritance.
6. Use diagrams that answer one question. See [diagrams.md](architecture/diagrams.md).

## Phase 4: Implement in small slices

Plan before you code.

1. Write a short plan for each task: steps, edge cases, and contracts. Put it in the issue or pull request.
2. Implement one vertical slice at a time. Each slice has a test and a visible result.
3. Name functions after the business meaning. Keep scope small. Use immutable bindings.
4. Use guard clauses, exhaustive pattern matching, direct loops, and dispatch tables instead of deep nesting.
5. Treat errors as explicit values. Separate expected errors from bugs. Fail fast on bugs.
6. Explain the reason in comments. Remove redundant generated comments.
7. Follow [coding.md](quality/coding.md), [tdd-gate.md](quality/tdd-gate.md), and the `implement-change` skill. Use `bin/tdd` to lock red, green, and refactor in one session. Use `plan-change` earlier for framing, decisions, and the task plan.

Tools: language server, `rg`, `fd`, `jq`, and `ast-grep`.

## Phase 5: Verify and debug

No single check is enough. Combine independent safety nets.

1. Test public boundaries and edge cases: `0`, `1`, `N`, empty, malformed, and timeout cases.
2. Prefer simple in-memory fakes and real fixtures to heavy mocks.
3. Add a failing test for each bug before you fix it. Fix the cause.
4. For LLM, scraping, or external APIs, add a golden dataset and an evaluation with a pass threshold.
5. Use containers or a real database for integration paths.
6. Use `git bisect` to find a regression commit.
7. Keep pull requests short. Let CI catch mechanical issues. Focus human review on architecture, business logic, and security.
8. Use structured logs with a trace ID, OpenTelemetry traces, and an error tracker where needed.
9. Follow [testing.md](quality/testing.md), [review.md](quality/review.md), [SECURITY.md](../SECURITY.md), and the `verify-change` skill. Use a fresh session for review.

## Phase 6: Refactor, measure, and deliver

Improve the code after it works and has tests.

1. Separate a refactoring commit from a behaviour change. Keep tests green after each step.
2. Inspect an assistant refactor diff for missing edge cases.
3. Measure before you optimize. Define the bottleneck in a number.
4. Fix the real bottleneck: network round trips, N+1 queries, repeated API or LLM calls, missing indexes, or allocations.
5. Use indexes, batching, streaming, and caching before micro-optimization. Move invariants out of loops.
6. Ship behind a feature flag when the change needs a gradual release.
7. Confirm a tested rollback path.
8. Watch deployment frequency, error rate, latency, saturation, and cost per request.
9. Follow [improvement.md](quality/improvement.md), [runbook.md](operations/runbook.md), `implement-change` for behaviour-preserving refactors, and `deliver-change` for measurement and release.

Tools: AST tools and codemods, profilers, benchmarks, CI/CD, and dependency and security scans.

## The loop in one view

1. Spec and ADR: [spec.md](spec.md), [adr/](adr/README.md)
2. Guards: formatter, linter, strict types, [AGENTS.md](../AGENTS.md), CI
3. Types and boundaries: [principles.md](design/principles.md)
4. Plan-first and vertical slice: [coding.md](quality/coding.md)
5. Verification: [testing.md](quality/testing.md), evals, focused review
6. Cleanup and production: [improvement.md](quality/improvement.md), [runbook.md](operations/runbook.md)

## Audit another repository

Read [audit.md](quality/audit.md) and run:

```sh
scripts/audit-repo.sh /path/to/repo /tmp/audit.md
```

The audit is static and read-only. It reports evidence gaps. Run target gates in an isolated environment.

## Optional processes

- Feature specification flow with Spec Kit: [specs/README.md](../specs/README.md) and [adapters/spec-kit/README.md](../adapters/spec-kit/README.md).
- Text, typography, and AI-writing review: [review-text skill](../.agents/skills/review-text/SKILL.md).
