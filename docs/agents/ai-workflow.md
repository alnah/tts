# AI workflow

This guide explains how to work with an AI coding assistant in this repository. The rules do not depend on one provider or model. Use `scripts/check.py` to verify assistant output. A human reviews and decides.

## Situation

The workflow starts from a stated goal and a small context. It ends with evidence from local commands and a fresh review. The assistant proposes changes; the human keeps control of merges and production.

## Problem

Assistants can hide scope changes, add dependencies, or weaken checks when a prompt lacks limits. Shared chat history also biases review. The steps below make the work visible and keep the evidence reproducible.

## Response

### Before you generate

1. State the goal and the scope in an issue, a feature specification, or a short prompt.
2. Give the assistant the project context: `AGENTS.md`, the relevant ADR, the specification, and the files to change.
3. Ask for a plan before code when the change affects more than one file or a public contract.
4. Keep `AGENTS.md` short. Put commands, tests, and conventions that the code does not show.
5. Do not paste secrets, personal data, or production credentials into a prompt.

### While you work

1. Write or update the test first.
2. Ask for the smallest change that makes the test pass.
3. Run `scripts/check.py` locally.
4. Ask the assistant for the command it ran and the output. A summary is not evidence.
5. Review the diff yourself. Look for hidden changes, new dependencies, and silent removals.

### Before you open a pull request

1. Run `scripts/check.py`.
2. Put the command and its output in the pull request.
3. Ask for a fresh review from a human or an agent that does not share the author's chat history.
4. Scan for secrets and new dependencies.
5. Confirm that docs, ADRs, and diagrams match the change.

### Rules that do not change with the tool

- Never let an assistant merge, deploy to production, or approve its own work.
- Never let an assistant weaken a gate to make a check pass.
- Treat generated code as untrusted input.
- Record decisions that are expensive to reverse in an ADR.
- Use the existing conventions before you invent a new one.
- Keep one intention per change.

## Evaluation

### Evidence and limits

Research gives mixed results on productivity. A controlled task with GitHub Copilot finished 55.8% faster ([Peng et al., 2023](https://arxiv.org/abs/2302.06590)). A randomized trial with experienced developers on their own projects found 19% longer completion time ([Becker et al., 2025](https://arxiv.org/abs/2507.09089)). A 2025 survey found that 84% of respondents use or plan to use AI tools, and 46% distrust the accuracy of AI output ([Stack Overflow, 2025](https://survey.stackoverflow.co/2025/ai)). Measure the effect in your own team. Do not generalize from a single task.

### Spec Kit

When the project enables Spec Kit, use the flow in [specs/README.md](../../specs/README.md). The shared artifacts are `.specify/memory/constitution.md` and `specs/<feature-id>/`. Agent-specific command files stay local.
