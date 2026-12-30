# Repository setup

GitHub stores these settings outside the repository. State as of 2026-12-30:

- `alnah/tts` is a public repository on GitHub Free.
- Labels exist from `.github/labels.yml`.
- Dependabot vulnerability alerts and automated security fixes are enabled.
- Local gates run through `scripts/check.py` and the local `pre-push` hook.
- Branch protection, rulesets, secret scanning, and private vulnerability reporting are available on the public repository. Configure them in the repository settings when needed.

## Local checks

Run the full gate before a push:

```sh
scripts/check.py
```

The local hook `.git/hooks/pre-push` runs the same gate. It is local only; it does not replace server-side protection.

## Branch protection

Protect `main` with these rules when branch protection is enabled:

- Require a pull request before merge.
- Require one approving review.
- Require review from Code Owners. `.github/CODEOWNERS` names the default owner.
- Require the `check` status from CI.
- Require branches to be up to date before merge.
- Block force pushes and deletion.

## Labels

`.github/labels.yml` defines these labels: `feature`, `bug`, `docs`, `security`, and `dependencies`.

## Security

- Enable private vulnerability reporting in the Security settings when available.
- Enable secret scanning and push protection when available.
- Keep model weights, reference wav files, `.env`, and local audio out of Git.

## Documentation drift

Add code and document pairs to `scripts/doc-drift-pairs.txt`. `scripts/check.py` passes those pairs to `scripts/check-doc-drift.sh`. CI runs `scripts/check.py`, so the pairs run on every pull request.

## Release

A push to a tag that starts with `v` runs the release workflow. The workflow creates a GitHub release with generated notes. Before you push a tag:

1. Update `CHANGELOG.md`.
2. Confirm that CI passes on the tagged commit.
3. Keep the previous output wav and cache path for rollback.
