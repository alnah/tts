import importlib.util
import subprocess
import sys
import types
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent


def load_eval_module() -> Any:
    spec = importlib.util.spec_from_file_location("eval_emails", ROOT / "scripts" / "eval_emails.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["eval_emails"] = module
    spec.loader.exec_module(module)
    return module


def test_eval_emails_text_passes() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "eval_emails.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "text score: 10/10" in result.stdout


def test_concat_audio_pieces_rejects_empty_audio() -> None:
    module = load_eval_module()
    with pytest.raises(ValueError, match="empty audio"):
        module.concat_audio_pieces([SimpleNamespace(audio=np.zeros(0, dtype=np.float32))])
    joined = module.concat_audio_pieces(
        [
            SimpleNamespace(audio=np.ones(2, dtype=np.float32)),
            SimpleNamespace(audio=np.zeros(0, dtype=np.float32)),
        ]
    )
    assert joined.shape == (2,)


def test_run_audio_uses_fake_tts_and_asr(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    module = load_eval_module()
    calls: list[dict[str, object]] = []
    sentinel = object()

    class FakeTTS:
        sample_rate = 24000

        def generate(self, **kwargs: object) -> list[SimpleNamespace]:
            calls.append(kwargs)
            return [SimpleNamespace(audio=np.full(2400, 0.5, dtype=np.float32))]

    class FakeASR:
        def generate(self, path: str) -> SimpleNamespace:
            calls.append({"asr_path": path})
            return SimpleNamespace(text="premier")

    def fake_load_audio(path: str, sample_rate: int) -> object:
        calls.append({"ref_path": path, "ref_sample_rate": sample_rate})
        return sentinel

    package = types.ModuleType("mlx_audio")
    utils = types.ModuleType("mlx_audio.utils")
    utils.__dict__["load_audio"] = fake_load_audio
    tts_pkg = types.ModuleType("mlx_audio.tts")
    tts_utils = types.ModuleType("mlx_audio.tts.utils")
    tts_utils.__dict__["load_model"] = lambda path: FakeTTS()
    stt_pkg = types.ModuleType("mlx_audio.stt")
    stt_utils = types.ModuleType("mlx_audio.stt.utils")
    stt_utils.__dict__["load_model"] = lambda path: FakeASR()
    for name, mod in {
        "mlx_audio": package,
        "mlx_audio.utils": utils,
        "mlx_audio.tts": tts_pkg,
        "mlx_audio.tts.utils": tts_utils,
        "mlx_audio.stt": stt_pkg,
        "mlx_audio.stt.utils": stt_utils,
    }.items():
        monkeypatch.setitem(sys.modules, name, mod)

    case = {
        "id": "ordinal_first",
        "input": "1er",
        "expected_spoken": "premier",
        "required_terms": ["premier"],
    }
    report = module.run_audio(
        [case],
        "fake-model",
        tmp_path / "ref.wav",
        "Bonjour.",
        "fake-asr",
        tmp_path / "audio",
        "french",
    )
    assert report["passed"] == 1
    assert report["total"] == 1
    assert any(str(call.get("asr_path", "")).endswith("ordinal_first.wav") for call in calls)
    tts_call = next(call for call in calls if "lang_code" in call)
    assert tts_call["lang_code"] == "french"
    assert tts_call["ref_audio"] is sentinel
    assert tts_call["ref_text"] == "Bonjour."
    assert any(call.get("ref_path") == str(tmp_path / "ref.wav") for call in calls)


def test_run_audio_rejects_empty_generation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    module = load_eval_module()

    class EmptyTTS:
        sample_rate = 24000

        def generate(self, **kwargs: object) -> list[SimpleNamespace]:
            del kwargs
            return [SimpleNamespace(audio=np.zeros(0, dtype=np.float32))]

    package = types.ModuleType("mlx_audio")
    utils = types.ModuleType("mlx_audio.utils")
    utils.__dict__["load_audio"] = lambda path, sample_rate: object()
    tts_pkg = types.ModuleType("mlx_audio.tts")
    tts_utils = types.ModuleType("mlx_audio.tts.utils")
    tts_utils.__dict__["load_model"] = lambda path: EmptyTTS()
    stt_pkg = types.ModuleType("mlx_audio.stt")
    stt_utils = types.ModuleType("mlx_audio.stt.utils")
    stt_utils.__dict__["load_model"] = lambda path: object()
    for name, mod in {
        "mlx_audio": package,
        "mlx_audio.utils": utils,
        "mlx_audio.tts": tts_pkg,
        "mlx_audio.tts.utils": tts_utils,
        "mlx_audio.stt": stt_pkg,
        "mlx_audio.stt.utils": stt_utils,
    }.items():
        monkeypatch.setitem(sys.modules, name, mod)

    case = {
        "id": "empty_case",
        "input": "1er",
        "expected_spoken": "premier",
        "required_terms": ["premier"],
    }
    with pytest.raises(ValueError, match="empty_case: empty audio"):
        module.run_audio(
            [case],
            "fake-model",
            tmp_path / "ref.wav",
            "Bonjour.",
            "fake-asr",
            tmp_path / "audio",
            "french",
        )
