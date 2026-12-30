# Skill evaluation

Check that Pi selects the right skill from its name and description, and that the skill changes the agent action on a real task. Run this evaluation when a skill name, description, or workflow changes.

## Situation

The evaluation does not name the target skill in the prompt. Each run starts in a fresh session. Record the first skill Pi loads, or `none`. Load one skill only. Do not read all skill files.

## Problem

A good skill can fail in two ways. Pi may select the wrong skill, or the selected skill may not change the agent action. Outcome checks also need a stable baseline and a cost limit.

## Response

### Selection check

Start a fresh session in a temporary copy for each prompt. Do not name the skill in the prompt. Record the first skill Pi loads, or `none`. Load one skill only. Do not read all skill files.

| Skill | Should select | Should skip |
| --- | --- | --- |
| `plan-change` | Plan a chunking change. Write an ADR for the cache layout. Split the pronunciation fix into vertical slices. | Fix the failing normalise test. Run `scripts/check.py`. Rewrite this README section. |
| `implement-change` | Implement the approved cache change with TDD. Write a failing test for the number parser, then fix it. Refactor these helpers without changing behavior. | Review this pull request. Draft the commit message. Document the new option. |
| `verify-change` | Check the edge cases for this change. Debug the flaky spoken-form evaluation and prepare a fresh review. Review this diff against the plan. | Implement the approved plan. Split this diff into commits. Plan the config migration. |
| `deliver-change` | Measure the RTF bottleneck before and after. Prepare a release note and rollback path. Write the incident postmortem. | Implement the approved plan. Review this pull request. Refactor these functions. |
| `write-docs` | Update the ADR and CHANGELOG for this contract change. Write a design note on the chunk boundary. This README no longer matches the code. | Implement the retry flag. Run `scripts/check.py`. Commit the documentation changes. |
| `review-text` | Review this Markdown page for plain language and typography. `scripts/check.py` failed; find the text finding. Check this generated documentation edit. | Write the design note for the new boundary. Commit the documentation changes. Plan the README restructure. |

Pass rule: the expected skill wins for every prompt in its row, and near misses select another skill or `none`.

For a small change, test 3 to 6 targeted prompts. Run the full 36-prompt matrix only before a release or a skill overhaul.

### Outcome check

Pick one bounded task per skill and one deliverable. For `deliver-change`, use a measurement-only task or one named hotspot. Do not ask for a full script rewrite. Stop a run at 300 seconds. Run it once with the skill and once without it in a fresh session. Do not delete `.agents/skills/<name>/`: `scripts/check.py` requires every skill file. For the run without the procedure, create a fresh temporary copy and a new Git repository with one commit. Replace each skill body with a neutral stub that keeps the name, description, and headings. Start Pi with `--no-skills`. Verify that `scripts/check.py` passes and no procedure loads. Record:

- selected skill and loaded files
- required commands or paths the agent executed
- checks, test results, and final diff
- input and output tokens, duration, and review findings

One run is a signal, not proof. Repeat when the result decides a skill change.

## Evaluation

### Response to a failure

- Selection failure: change the name or description first. Add trigger words that match the task.
- Action failure: add one concrete command, path, or stop condition. Remove instructions the model already follows.
- Cost failure: shorten the body and move rare detail to a reference file.
- Cost failure: load one skill only. Do not read every skill, use wildcard reads, or follow cross-skill names.
- Record the result in the pull request when a skill changes.
