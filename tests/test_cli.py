import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import soundfile as sf

from tts import cli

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


@pytest.mark.parametrize(
    ("extra", "message"),
    [
        (["--temperature", "nan"], "temperature"),
        (["--temperature", "inf"], "temperature"),
        (["--max-tokens", "0"], "--max-tokens"),
        (["--chunk-chars", "0"], "--chunk-chars"),
        (["--hard-max", "0"], "--hard-max"),
        (["--pause", "-1"], "--pause"),
        (["--paragraph-pause", "-1"], "paragraph-pause"),
    ],
)
def test_cli_rejects_invalid_numeric_options(tmp_path: Path, extra: list[str], message: str) -> None:
    source = tmp_path / "sample.txt"
    source.write_text("", encoding="utf-8")
    result = run_cli(str(source), "--model", "fake", "--dry-run", *extra)
    assert result.returncode == 1
    assert message in result.stderr


def test_cli_rejects_missing_reference_audio(tmp_path: Path) -> None:
    source = tmp_path / "sample.txt"
    source.write_text("Hello.", encoding="utf-8")
    result = run_cli(
        str(source),
        "--model",
        "fake",
        "--ref-audio",
        str(tmp_path / "missing.wav"),
        "--ref-text",
        "Hello.",
        "--dry-run",
    )
    assert result.returncode == 1
    assert "reference audio not found" in result.stderr


def test_cli_rejects_incompatible_reference_flags(tmp_path: Path) -> None:
    source = tmp_path / "sample.txt"
    source.write_text("Hello.", encoding="utf-8")
    reference = tmp_path / "ref.wav"
    reference.write_bytes(b"not audio")
    with_voice = run_cli(
        str(source),
        "--model",
        "fake",
        "--ref-audio",
        str(reference),
        "--ref-text",
        "Hello.",
        "--voice",
        "Ryan",
        "--dry-run",
    )
    assert with_voice.returncode == 1
    assert "cannot combine" in with_voice.stderr
    without_audio = run_cli(
        str(source),
        "--model",
        "fake",
        "--ref-text",
        "Hello.",
        "--dry-run",
    )
    assert without_audio.returncode == 1
    assert "--ref-text requires --ref-audio" in without_audio.stderr


def test_cli_reports_synthesis_error_without_traceback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    class FailingModel:
        sample_rate = 24000
        config = SimpleNamespace(tts_model_type="base")

        def generate(self, **kwargs: object) -> list[SimpleNamespace]:
            del kwargs
            raise ValueError("unsupported voice")

    source = tmp_path / "book.txt"
    source.write_text("Bonjour école.", encoding="utf-8")
    monkeypatch.setattr(cli, "load_tts_model", lambda path: FailingModel())
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "tts",
            str(source),
            "--model",
            "fake-model",
            "--lang",
            "french",
            "-o",
            str(tmp_path / "out.wav"),
        ],
    )
    assert cli.main() == 1
    stderr = capsys.readouterr().err
    assert "error:" in stderr
    assert "unsupported voice" in stderr
    assert "Traceback" not in stderr


def test_cli_reports_empty_audio_without_traceback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    class EmptyModel:
        sample_rate = 24000
        config = SimpleNamespace(tts_model_type="base")

        def generate(self, **kwargs: object) -> list[SimpleNamespace]:
            del kwargs
            return [SimpleNamespace(audio=np.zeros(0, dtype=np.float32))]

    source = tmp_path / "book.txt"
    source.write_text("Bonjour école.", encoding="utf-8")
    monkeypatch.setattr(cli, "load_tts_model", lambda path: EmptyModel())
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "tts",
            str(source),
            "--model",
            "fake-model",
            "--lang",
            "french",
            "-o",
            str(tmp_path / "out.wav"),
        ],
    )
    assert cli.main() == 1
    stderr = capsys.readouterr().err
    assert "empty audio for chunk 1" in stderr
    assert "Traceback" not in stderr


def test_cli_synthesis_loop_uses_fake_model_and_cache(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    calls: list[dict[str, object]] = []

    class FakeModel:
        sample_rate = 24000
        config = SimpleNamespace(tts_model_type="base")

        def generate(self, **kwargs: object) -> list[SimpleNamespace]:
            calls.append(kwargs)
            return [SimpleNamespace(audio=np.full(2400, 0.5, dtype=np.float32))]

    source = tmp_path / "book.txt"
    source.write_text("Bonjour école.", encoding="utf-8")
    output = tmp_path / "out" / "book.wav"
    monkeypatch.setattr(cli, "load_tts_model", lambda path: FakeModel())
    argv = [
        "tts",
        str(source),
        "--model",
        "fake-model",
        "--lang",
        "french",
        "-o",
        str(output),
    ]
    monkeypatch.setattr(sys, "argv", argv)

    assert cli.main() == 0
    assert len(calls) == 1
    assert calls[0]["lang_code"] == "french"
    assert calls[0]["text"] == "Bonjour école."
    assert output.exists()
    audio, sample_rate = sf.read(output, dtype="float32")
    assert sample_rate == 24000
    assert np.isclose(np.max(np.abs(audio)), 0.99)
    assert (output.with_suffix(".parts") / "0001.wav").is_file()
    assert (output.with_suffix(".parts") / "0001.key").is_file()
    capsys.readouterr()

    assert cli.main() == 0
    assert len(calls) == 1
    assert "cached" in capsys.readouterr().out
