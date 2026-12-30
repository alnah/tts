# Spec Kit adapter

[Spec Kit](https://github.com/github/spec-kit) is an optional toolkit for spec-driven work with coding agents. This adapter keeps the shared artifacts in the repository and keeps agent-specific command files out of the core.

## Prerequisites

- Python 3.11 or newer.
- `uv`.
- A coding agent that Spec Kit supports.

## Install in an existing repository

Start from a clean branch so the generated files are easy to review.

```sh
uv tool install specify-cli
specify init --here --force --integration <key>
```

The command adds shared files under `.specify/` and command or skill files for the selected agent integration. Review the diff before you continue.

Choose `<key>` from the Spec Kit integration list for your agent. Run the command again with another key when you change agent.

## What to version

- `.specify/memory/constitution.md`
- `.specify/templates/overrides/` when the project overrides a template
- `specs/<feature-id>/spec.md`
- `specs/<feature-id>/plan.md`
- `specs/<feature-id>/tasks.md`
- `specs/<feature-id>/research.md`
- `specs/<feature-id>/data-model.md`
- `specs/<feature-id>/contracts/`
- `specs/<feature-id>/checklists/`

## What to keep local

The agent-specific command and skill files are integration outputs. Keep them out of the core commit:

- `.github/prompts/`
- `.github/skills/`
- `.claude/`
- `.cursor/`
- other agent directories named by your integration

They are listed in `.gitignore`. Reinstall them per clone with `specify init --here --force --integration <key>`.

## Workflow

1. Create or check the constitution: `/speckit-constitution`
2. Specify the feature: `/speckit-specify`
3. Clarify open points: `/speckit-clarify`
4. Write the plan: `/speckit-plan`
5. Split the tasks: `/speckit-tasks`
6. Check consistency: `/speckit-analyze`
7. Implement: `/speckit-implement`
8. Check remaining gaps: `/speckit-converge`

Run one step at a time. Review each result before you continue.

Optional extensions:

```sh
specify extension add bug
specify extension add assess
```

`bug` stores reports under `.specify/bugs/<slug>/`. `assess` stores reports under `.specify/assessments/<slug>/`.

## Limits

- Spec Kit is an open-source GitHub project. Its commands and templates change between releases. Pin the CLI version in your environment and review upgrades.
- The generated command files depend on the agent integration. They are not portable.
- Spec Kit does not replace `bin/check`, tests, or CI. The project gates stay the final check.
- The core repository works without Spec Kit. Remove `.specify/`, `specs/`, and this adapter if the team does not use it.

## Sources

- [Spec Kit README](https://github.com/github/spec-kit)
- [Spec Kit: existing projects](https://github.github.io/spec-kit/how-to/existing-projects.html)
- [Spec Kit: integrations](https://github.github.io/spec-kit/integrations/index.html)
