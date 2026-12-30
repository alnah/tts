# Security

Apply these rules to human-written and AI-generated code.

## Situation

Use these rules for code, configuration, prompts, issues, pull requests, and logs. The repository stores local models and audio tools. A leaked token or a weak dependency can expose the operator or the machine.

## Problem

Secrets leak through commits, logs, prompts, and history. New dependencies add maintenance and supply-chain risk. Generated code can contain security flaws even when it looks correct. The rules below reduce those risks.

## Response

### Secrets

- Never commit passwords, tokens, private keys, cookies, session IDs, or connection strings.
- Store variable names in `.env.example`. Store values outside the repository.
- Do not paste secrets into a prompt, an issue, a pull request, or a log.
- If a secret leaks, name it, rotate it, and remove it from history. The value is compromised as soon as it is exposed.

### Dependencies

- Review a new dependency before you add it. Check its maintenance, licence, and size.
- Pin versions and commit the lock file.
- Run dependency and licence checks in the adapter or CI.
- Update dependencies on a schedule. Read the changelog and run the tests.
- Remove a dependency when the project no longer needs it.

### AI-generated code

- Treat generated code as untrusted input. Read it, test it, and check edge cases.
- Veracode's [2025 GenAI code security report](https://www.veracode.com/resources/analyst-reports/2025-genai-code-security-report/) found security flaws in 45% of the AI-generated code samples it tested. Use a security scan and a review.
- Do not let an agent read production secrets, run a production deploy, or approve its own change.
- Give the agent the smallest permission set it needs.

### Static and runtime checks

- Run static analysis with blocking rules in `scripts/lint.py`.
- Run tests in `scripts/test.py`.
- Use sanitizers or fuzzing when memory safety or untrusted input is at risk.
- Scan for known vulnerable dependencies in `scripts/check.py` or CI.

### Reporting

Use GitHub private vulnerability reporting. Do not open a public issue for an unpatched vulnerability.

## Evaluation

### Runtime limits

- Use feature flags to expose a change to a small audience first.
- Keep a tested rollback path.
- Log errors without personal data or secrets.
