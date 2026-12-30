# Single entry points for local checks. Requires `just`.

check:
    scripts/check.py

format:
    scripts/format.py

lint:
    scripts/lint.py

typecheck:
    scripts/typecheck.py

test:
    scripts/test.py

build:
    scripts/build.py

docs-drift code doc:
    scripts/check-doc-drift.sh {{code}} {{doc}}

tdd-status:
    scripts/tdd_gate.py status
