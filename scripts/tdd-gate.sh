#!/bin/sh
# Deterministic TDD phase gate. Usage: scripts/tdd-gate.sh <command> [options]
set -eu
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$script_dir/tdd_gate.py" "$@"
