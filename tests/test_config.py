import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ("repo_checks.py", "tdd_gate.py", "test_tdd_gate.py", "eval_emails.py")


def load_config() -> dict[str, Any]:
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def test_coverage_threshold_is_configured() -> None:
    config = load_config()
    assert config["tool"]["coverage"]["report"].get("fail_under", 0) >= 85


def test_doc_drift_pairs_include_text_module() -> None:
    pairs = (ROOT / "scripts" / "doc-drift-pairs.txt").read_text(encoding="utf-8")
    assert "tts/text.py docs/spec.md" in pairs


def test_quality_gates_include_all_scripts() -> None:
    config = load_config()
    ruff_exclude = [str(item) for item in config["tool"]["ruff"]["exclude"]]
    mypy_files = [str(item) for item in config["tool"]["mypy"]["files"]]
    for script in SCRIPTS:
        assert not any(script in item for item in ruff_exclude)
        assert f"scripts/{script}" in mypy_files
