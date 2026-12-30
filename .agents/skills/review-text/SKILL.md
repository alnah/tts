---
name: review-text
description: Review TTS repository Markdown for plain language, typography, and banned phrases. Use before a documentation pull request or after a large generated edit.
---

# Review text

## When to use

Use this skill before you open a documentation pull request, after a large generated or edited Markdown change, or when `scripts/check-text.sh` reports a finding.

## Steps

1. Run `scripts/check-text.sh`.
2. Check the document against ISO 24495-1:2023: reader, purpose early, short sentences, active voice, positive form, and actionable steps.
3. Check typography: straight apostrophe `'`, three dots `...`, no em dash, no curly quotes, and punctuation outside bold.
4. Check heading case: sentence case, except proper nouns, acronyms, product names, and the first word after a colon.
5. Remove banned phrases flagged by `scripts/check-text.sh`.
6. Replace a vague claim with a fact, a link, or nothing.
7. Keep the minimum edit. Do not rewrite correct text.
8. Run `scripts/check-text.sh` again.

## Checks

- [ ] No forbidden character.
- [ ] No empty summary or conclusion.
- [ ] No vague attribution or broader-context claim.
- [ ] Commands and links still work.
