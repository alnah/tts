# Repository setup

GitHub stores these settings outside the repository. Run these steps after the first push. Repeat them when you create a repository from this template.

## Create a project from the template

The repository is marked as a GitHub template. Create a new repository from it:

```sh
gh repo create <name> --template alnah/project-keel --private
```

Cloning the template and running `git init` also works when you do not use GitHub.

## Remote and first push

```sh
git remote add origin <url>
git push -u origin main
```

## Branch protection

The workflows use `actions/checkout@v7`. Protect `main` with these rules:

- Require a pull request before merge.
- Require one approving review.
- Require review from Code Owners. `.github/CODEOWNERS` names the default owner.
- Require the `check` status from CI.
- Require branches to be up to date before merge.
- Block force pushes and deletion.
- Include administrators in the rule when the team agrees.

## Plan limits

On GitHub Free with a private repository, the branch protection API returns `403 Upgrade to GitHub Pro or make this repository public`. Choose one option: make the repository public, upgrade to GitHub Pro, or use the local-only flow with no server protection.

## Labels

Create the labels in `.github/labels.yml`: `feature`, `bug`, `docs`, `security`, and `dependencies`. The issue templates use `feature` and `bug`.

## Security

- Enable private vulnerability reporting in the Security settings.
- Enable secret scanning and push protection when the plan includes them.
- Keep the reporting steps in `SECURITY.md` current.
- Add a security contact or team for private reports.

## Documentation drift

Add code and document pairs to `scripts/doc-drift-pairs.txt`. `bin/check` passes those pairs to `scripts/check-doc-drift.sh`. CI runs `bin/check`, so the pairs run on every pull request.

## Release

A push to a tag that starts with `v` runs the release workflow. The workflow creates a GitHub release with generated notes. Before you push a tag:

1. Update `CHANGELOG.md`.
2. Confirm that CI passes on the tagged commit.
3. Check the rollback path in the runbook.
