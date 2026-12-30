#!/bin/sh
# Static read-only audit of a repository against project-keel contracts.
# Usage: scripts/audit-repo.sh <path> [output.md]
set -eu
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$script_dir/audit_repo.py" "$@"
