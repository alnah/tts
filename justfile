# Single entry points for local checks. Requires `just`.
# The scripts in bin/ come from a language adapter.

check:
    bin/check

format:
    bin/format

lint:
    bin/lint

typecheck:
    bin/typecheck

test:
    bin/test

build:
    bin/build

docs-drift code doc:
    scripts/check-doc-drift.sh {{code}} {{doc}}

tdd-status:
    bin/tdd status
