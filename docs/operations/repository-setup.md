# Repository setup

GitHub stores these settings outside the repository. Run these steps after the first push. Repeat them when you create a repository from this template.

## Situation

`alnah/tts` is a public repository on GitHub Free. State as of 2026-12-30:

- Labels created from `.github/labels.yml`.
- Dependabot vulnerability alerts and automated security fixes enabled.
- The repository switched from private to public with backup branch `backup/2026-12-30-public-repo`.
- Branch protection, rulesets, secret scanning, and private vulnerability reporting are available on the public repository. Configure them in the repository settings.
- Local gates run through `scripts/check.py` and the local `pre-push` hook.

### Create a project from the template

The repository is marked as a GitHub template. Create a new repository from it:

```sh
gh repo create <name> --template alnah/project-keel --private
```

Cloning the template and running `git init` also works when you do not use GitHub.

## Problem

A repository without server-side rules accepts force pushes, deletions, and unreviewed merges. Missing security settings leave vulnerability reports without a private path. The limits below explain what each plan allows.

### Remote and first push

```sh
git remote add origin <url>
git push -u origin main
```

### Plan limits

On GitHub Free with a private repository, the branch protection API returns `403 Upgrade to GitHub Pro or make this repository public`. The local-only flow applies there: no server protection, and `scripts/check.py` plus the local `pre-push` hook guard pushes.

A public window does not keep the settings. When you switch the repository back to private, branch protection, private vulnerability reporting, and secret scanning turn off. Keep a public repository or upgrade to GitHub Pro to retain server-side rules.

## Response

### Branch protection

The workflows use `actions/checkout@v7`. Protect `main` with these rules:

- Require a pull request before merge.
- Require one approving review.
- Require review from Code Owners. `.github/CODEOWNERS` names the default owner.
- Require the `check` status from CI.
- Require branches to be up to date before merge.
- Block force pushes and deletion.
- Include administrators in the rule when the team agrees.

### Labels

Create the labels in `.github/labels.yml`: `feature`, `bug`, `docs`, `security`, and `dependencies`. The issue templates use `feature` and `bug`.

### Security

- Enable private vulnerability reporting in the Security settings when available.
- Enable secret scanning and push protection when available.
- Add a security contact or team for private reports.
- On private GitHub Free, report through a private channel or a direct contact instead of public issues.

### Documentation drift

Add code and document pairs to `scripts/doc-drift-pairs.txt`. `scripts/check.py` passes those pairs to `scripts/check-doc-drift.sh`. CI runs `scripts/check.py`, so the pairs run on every pull request.

## Evaluation

### Release

A push to a tag that starts with `v` runs the release workflow. The workflow creates a GitHub release with generated notes. Before you push a tag:

1. Update `CHANGELOG.md`.
2. Confirm that CI passes on the tagged commit.
3. Check the rollback path in the runbook.
