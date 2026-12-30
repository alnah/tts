# Skill evaluation

Check that Pi selects the right skill from its name and description, and that the skill changes the agent action on a real task.

## Selection check

Start a fresh session for each prompt. Do not name the skill in the prompt. Record the first skill Pi loads, or `none`.

Examples for `plan-change`: "Plan a chunking change" should select it; "Run scripts/check.py" should skip it. Add one or two examples for the changed skill and its nearest neighbor.

## Outcome check

Pick one bounded TTS task and one deliverable. Run it once with the skill and once without it in a fresh session. Record the commands executed, checks run, final diff, and review findings. One run is a signal, not proof.

## Response to a failure

- Selection failure: change the name or description first. Add trigger words that match the task.
- Action failure: add one concrete command, path, or stop condition. Remove instructions the model already follows.
- Cost failure: shorten the body and move rare detail to a reference file.
- Record the result in the pull request when a skill changes.
