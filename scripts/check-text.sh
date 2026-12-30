#!/bin/sh
# Check Markdown files for forbidden typography and common AI-writing patterns.
set -eu
cd "${1:-$(dirname "$0")/..}" || exit 1

failed=0

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  md_files=$(git ls-files --cached --others --exclude-standard -- '*.md')
else
  md_files=$(find . -name '*.md' -not -path './.git/*' -not -path './.venv/*' -not -path './models/*' -not -path './out/*')
fi

curly=$(printf '\342\200\231')
ellipsis=$(printf '\342\200\246')
emdash=$(printf '\342\200\224')
found=$(printf '%s\n' "$md_files" | xargs -I{} grep -l "$curly" '{}' 2>/dev/null || true)
if [ -n "$found" ]; then
  echo "curly apostrophe found in:" >&2
  echo "$found" >&2
  failed=1
fi
found=$(printf '%s\n' "$md_files" | xargs -I{} grep -l "$ellipsis" '{}' 2>/dev/null || true)
if [ -n "$found" ]; then
  echo "single-character ellipsis found in:" >&2
  echo "$found" >&2
  failed=1
fi
found=$(printf '%s\n' "$md_files" | xargs -I{} grep -l "$emdash" '{}' 2>/dev/null || true)
if [ -n "$found" ]; then
  echo "em dash found in:" >&2
  echo "$found" >&2
  failed=1
fi

pattern='crucial|pivotal|seamlessly|delv(e|ing)|tapestry|testament|underscor(e|ing)|showcas(e|ing)|foster(ing)?|enhanc(e|ing)|vibrant|intricate|meticulous|not only|in conclusion|in summary|serves as|stands as'
matches=$(printf '%s\n' "$md_files" | xargs -I{} grep -niE "$pattern" '{}' 2>/dev/null | grep -v '^./scripts/check-text.sh' || true)
if [ -n "$matches" ]; then
  echo "AI-writing pattern found:" >&2
  echo "$matches" >&2
  failed=1
fi

if [ "$failed" -ne 0 ]; then
  exit 1
fi
echo "Text checks passed."
