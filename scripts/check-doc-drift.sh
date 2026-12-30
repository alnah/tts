#!/bin/sh
# Report when a document changed before the code it describes.
# Usage: scripts/check-doc-drift.sh <code_path> <doc_path> [<code_path> <doc_path> ...]
set -eu

if [ "$#" -lt 2 ]; then
  echo "usage: $0 <code_path> <doc_path> [<code_path> <doc_path> ...]" >&2
  exit 2
fi

status=0

while [ "$#" -ge 2 ]; do
  code_path=$1
  doc_path=$2
  shift 2

  code_rev=$(git log -1 --format=%H -- "$code_path" 2>/dev/null || true)
  doc_rev=$(git log -1 --format=%H -- "$doc_path" 2>/dev/null || true)
  shallow=$(git rev-parse --git-path shallow 2>/dev/null || true)

  if [ -z "$code_rev" ] || [ -z "$doc_rev" ]; then
    echo "can't tell: no commit touches $code_path or $doc_path"
    continue
  fi

  if [ -n "$shallow" ] && [ -f "$shallow" ] && grep -qx -e "$code_rev" -e "$doc_rev" "$shallow"; then
    echo "can't tell: shallow history for $code_path or $doc_path"
    continue
  fi

  if [ "$code_rev" = "$doc_rev" ]; then
    echo "current: changed together: $doc_path"
  elif git merge-base --is-ancestor "$doc_rev" "$code_rev"; then
    echo "stale: code changed after doc: $code_path -> $doc_path"
    status=1
  elif git merge-base --is-ancestor "$code_rev" "$doc_rev"; then
    echo "current: doc changed after code: $doc_path"
  else
    echo "can't tell: unrelated history for $code_path and $doc_path"
  fi
done

exit "$status"
