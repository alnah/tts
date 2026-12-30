import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_check_text_rejects_forbidden_typography(tmp_path: Path) -> None:
    (tmp_path / "page.md").write_text("bad \u2014 dash\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_text.py"), str(tmp_path)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "em dash found in:" in result.stderr


def test_check_text_accepts_clean_markdown(tmp_path: Path) -> None:
    (tmp_path / "page.md").write_text("Clean text.\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_text.py"), str(tmp_path)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "Text checks passed." in result.stdout
