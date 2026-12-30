# Skill evaluation

Check that Pi selects the right skill from its name and description, and that the skill changes the agent action on a real task. Run this evaluation when a skill name, description, or workflow changes.

## Situation

The evaluation does not name the target skill in the prompt. Each run starts in a fresh session. Record the first skill Pi loads, or `none`. Load one skill only. Do not read all skill files.

## Problem

A skill can fail in two ways. Pi may select the wrong skill, or the selected skill may not change the agent action. A short prompt set catches most selection mistakes without a large test harness.

## Response

### Selection check

Start a fresh session for each prompt. Do not name the skill in the prompt. Record the first skill Pi loads, or `none`.

| Skill | Should select | Should skip |
| --- | --- | --- |
| `plan-change` | Plan a chunking change. Write an ADR for the cache layout. Split the pronunciation fix into vertical slices. | Fix the failing normalise test. Run `scripts/check.py`. Rewrite this README section. |
| `implement-change` | Implement the approved cache change with TDD. Write a failing test for the number parser, then fix it. Refactor these helpers without changing behavior. | Review this pull request. Draft the commit message. Document the new option. |
| `verify-change` | Check the edge cases for this change. Debug the flaky spoken-form evaluation and prepare a fresh review. Review this diff against the plan. | Implement the approved plan. Split this diff into commits. Plan the config migration. |
| `deliver-change` | Measure the RTF bottleneck before and after. Prepare a release note and rollback path. Write the incident postmortem. | Implement the approved plan. Review this pull request. Refactor these functions. |
| `write-docs` | Update the ADR and CHANGELOG for this contract change. Write a design note on the chunk boundary. This README no longer matches the code. | Implement the retry flag. Run `scripts/check.py`. Commit the documentation changes. |
| `review-text` | Review this Markdown page for plain language and typography. `scripts/check.py` failed; find the text finding. Check this generated documentation edit. | Write the design note for the new boundary. Commit the documentation changes. Plan the README restructure. |

Pass rule: the expected skill wins for every prompt in its row, and near misses select another skill or `none`.

### Outcome check

For one skill change, run one bounded TTS task with the skill and once without it in a fresh session. Record the commands executed, checks run, final diff, and review findings. Do not delete `.agents/skills/<name>/`: `scripts/check.py` requires every skill file. One run is a signal, not proof. Repeat when the result decides a skill change.

## Evaluation

### Response to a failure

- Selection failure: change the name or description first. Add trigger words that match the task.
- Action failure: add one concrete command, path, or stop condition. Remove instructions the model already follows.
- Cost failure: shorten the body and move rare detail to a reference file.
- Record the result in the pull request when a skill changes.
