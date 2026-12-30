# Security

Apply these rules to human-written and AI-generated code.

## Situation

Use these rules for code, configuration, prompts, issues, pull requests, and logs. The repository stores local models and audio tools. A leaked token or a weak dependency can expose the operator or the machine.

## Problem

Secrets leak through commits, logs, prompts, and history. New dependencies add maintenance and supply-chain risk. Generated code can contain security flaws even when it looks correct. Reference audio and model weights also need clear storage and rights rules.

## Response

### Secrets

- Never commit passwords, tokens, private keys, cookies, session IDs, or connection strings.
- Store variable names in `.env.example`. Store values outside the repository.
- Do not paste secrets into a prompt, an issue, a pull request, or a log.
- If a secret leaks, name it, rotate it, and remove it from history. The value is compromised as soon as it is exposed.

### Dependencies

- Review a new dependency before you add it. Check its maintenance, licence, and size.
- Pin versions and commit `uv.lock`.
- Run dependency and licence checks in CI when available.
- Update dependencies on a schedule. Read the changelog and run the tests.
- Remove a dependency when the project no longer needs it.

### AI-generated code

- Treat generated code as untrusted input. Read it, test it, and check edge cases.
- Veracode's [2025 GenAI code security report](https://www.veracode.com/resources/analyst-reports/2025-genai-code-security-report/) found security flaws in 45% of the AI-generated code samples it tested. Use a security scan and a review.
- Do not let an agent read local tokens, publish model output without review, or approve its own change.
- Give the agent the smallest permission set it needs.

### Local assets and rights

- Models stay under `models/` and reference wav files stay under `ref/`.
- Do not commit model weights, large audio files, or private reference recordings.
- Reference audio requires consent and rights. Ask before you add a new voice.
- Keep transcripts and metadata in `ref/*.txt` without personal data that is not required.

### Static and runtime checks

- Run static analysis with blocking rules in `scripts/lint.py`.
- Run tests in `scripts/test.py`.
- Scan workflow files with `scripts/config.py`.

### Reporting

Use GitHub private vulnerability reporting. Do not open a public issue for an unpatched vulnerability.

## Evaluation

### Runtime limits

- Keep one output file per batch run and keep the previous wav for rollback.
- Check the chunk plan with `--dry-run` before a large run.
- Log errors without personal data or secrets.
