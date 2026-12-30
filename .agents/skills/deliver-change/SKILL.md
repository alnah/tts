---
name: deliver-change
description: Measure performance, prepare a release, and check production behavior. Use when optimizing a bottleneck, shipping with a feature flag, checking rollback or production health, or writing an incident postmortem.
---

# Deliver change

## When to use

Use this skill when a bottleneck needs a measured fix, a release needs a flag, rollback, or health check, production metrics need a review, or an incident needs a postmortem. The work must stay on one task: measurement, release, or postmortem. Do not load another skill or list other skill files.

## Steps

1. Read [improvement.md](../../../docs/quality/improvement.md) and [runbook.md](../../../docs/operations/runbook.md) when relevant. Keep one task in scope: measurement, release, or postmortem. Budget: 4 minutes wall clock and at most 10 shell commands. Stop at the limit and report partial results.
2. Use commands and scripts already in the repository. Write temporary scripts and fixtures only under `.tdd/eval/` in the repository, never under `/tmp` or outside the repository. Always pass the repository path as the first argument to a benchmark script. Do not install tools, add a runtime, or rewrite a script in another language without an ADR and human approval.
3. Measure the unchanged script once before editing. Record the number, command, hardware, and dataset. Stop after this step for a measurement-only task.
4. For an optimization task, edit the repository file in place. Fix the bottleneck at the right level: algorithm, query, index, batching, streaming, caching, or network call. Do not prototype a candidate in a separate location.
5. For an optimization task, re-measure the edited repository file and keep the before and after numbers in the pull request. Run `scripts/check.py`.
6. Prepare the feature flag when the change needs a gradual release. A human deploys.
7. Confirm the rollback path before a human deploys.
8. Watch latency, traffic, errors, saturation, deployment frequency, and cost per request.
9. Record incidents in a blameless postmortem and add a regression test.

Stop after three failed attempts, 8 investigative commands, the command limit, or the time limit. Stop when the task needs a deploy, install, or benchmark script outside the workspace. Report the gap instead of expanding scope.

## Checks

- [ ] Scope stays on measurement, release, or postmortem.
- [ ] `scripts/check.py` passes when code changes.
- [ ] Before and after measurements recorded.
- [ ] Benchmark scripts stay inside the workspace.
- [ ] Command and time budget respected.
- [ ] No undeclared runtime dependency.
- [ ] Rollback path tested.
- [ ] Flag documented when used.
- [ ] Runbook updated.
