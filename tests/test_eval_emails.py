import subprocess
import sys
from pathlib import Path


def test_eval_emails_text_passes() -> None:
    root = Path(__file__).resolve().parent.parent
    result = subprocess.run(
        [sys.executable, str(root / "scripts" / "eval_emails.py")],
        cwd=root,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "text score: 5/5" in result.stdout
