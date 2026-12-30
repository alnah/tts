---
name: deliver-change
description: Measure batch TTS performance, prepare a release, and check rollback behavior. Use when optimizing RTF or memory, preparing a release note, checking an output rollback, or writing a local incident postmortem.
---

# Deliver change

## When to use

Use this skill when a batch generation bottleneck needs a measured fix, a release needs a changelog entry and rollback check, audio metrics need a review, or a bad run needs a postmortem. Keep one task in scope: measurement, release, or postmortem. Do not load another skill or list other skill files.

## Steps

1. Read [improvement.md](../../../docs/quality/improvement.md) and [runbook.md](../../../docs/operations/runbook.md) when relevant. Keep one task in scope: measurement, release, or postmortem. Budget: 4 minutes wall clock and at most 10 shell commands. Stop at the limit and report partial results.
2. Use commands and scripts already in the repository. Write temporary scripts and fixtures only under `.tdd/eval/` in the repository, never under `/tmp` or outside the repository. Always pass the repository path as the first argument to a benchmark script. Do not install tools or add a runtime without an ADR and human approval.
3. Measure the unchanged script once before editing. Record RTF, wall time, peak memory, model precision, hardware, and sample text. Stop after this step for a measurement-only task.
4. For an optimization task, edit the repository file in place. Fix the real bottleneck: chunk size, model load reuse, cache hit, text normalisation, or concatenation.
5. Re-measure the edited repository file and keep before and after numbers in the pull request. Run `scripts/check.py`.
6. Update `CHANGELOG.md` for a release. A human creates the tag and release.
7. Keep the previous output wav and `<output>.parts/` cache path before a run that replaces a good result. Confirm the rollback path.
8. Check generation duration, peak memory, RTF, and runaway chunk warnings.
9. Record repeated loop failures or wrong outputs in a blameless postmortem and add a regression test.

Stop after three failed attempts, 8 investigative commands, the command limit, or the time limit. Stop when the task needs a model download, system install, or benchmark script outside the workspace. Report the gap instead of expanding scope.

## Checks

- [ ] Scope stays on measurement, release, or postmortem.
- [ ] `scripts/check.py` passes when code changes.
- [ ] Before and after RTF and memory recorded.
- [ ] Benchmark scripts stay inside the workspace.
- [ ] Command and time budget respected.
- [ ] No undeclared runtime dependency.
- [ ] Rollback path checked for the output wav and chunk cache.
- [ ] Changelog entry added for a release.
- [ ] Runbook updated.
