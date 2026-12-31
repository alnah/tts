import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "tts", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def test_cli_dry_run_accepts_language_alias(tmp_path: Path) -> None:
    source = tmp_path / "sample.txt"
    source.write_text("Olá mundo.", encoding="utf-8")
    result = run_cli(str(source), "--model", "fake", "--lang", "pt-br", "--dry-run")
    assert result.returncode == 0, result.stderr
    assert "1 chunks" in result.stdout


def test_cli_rejects_unknown_language(tmp_path: Path) -> None:
    source = tmp_path / "sample.txt"
    source.write_text("Hello.", encoding="utf-8")
    result = run_cli(str(source), "--model", "fake", "--lang", "german", "--dry-run")
    assert result.returncode == 1
    assert "unsupported language" in result.stderr


def test_cli_say_numbers_requires_language(tmp_path: Path) -> None:
    source = tmp_path / "sample.txt"
    source.write_text("Hello.", encoding="utf-8")
    result = run_cli(str(source), "--model", "fake", "--say-numbers", "--dry-run")
    assert result.returncode == 1
    assert "--say-numbers requires an explicit --lang" in result.stderr
