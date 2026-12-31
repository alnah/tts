import sys
import types
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from tts import synthesis


def test_load_reference_uses_public_mlx_loader(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[str, int]] = []
    sentinel = object()

    def fake_load_audio(path: str, sample_rate: int) -> object:
        calls.append((path, sample_rate))
        return sentinel

    package = types.ModuleType("mlx_audio")
    utils = types.ModuleType("mlx_audio.utils")
    utils.__dict__["load_audio"] = fake_load_audio
    monkeypatch.setitem(sys.modules, "mlx_audio", package)
    monkeypatch.setitem(sys.modules, "mlx_audio.utils", utils)
    result = synthesis.load_reference("ref.wav", 24000)
    assert result is sentinel
    assert calls == [("ref.wav", 24000)]


def test_chunk_token_cap() -> None:
    assert synthesis.chunk_token_cap("") == 128
    assert synthesis.chunk_token_cap("a" * 100) == 284


def test_synthesize_chunk_generates_and_writes(tmp_path: Path) -> None:
    calls: list[tuple[str, int]] = []

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        calls.append((chunk, max_tokens))
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    data, cached = synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    assert cached is False
    assert data.shape == (4,)
    assert calls == [("Bonjour.", synthesis.chunk_token_cap("Bonjour."))]
    assert part.exists()


def test_synthesize_chunk_reuses_cache(tmp_path: Path) -> None:
    calls = 0

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        nonlocal calls
        calls += 1
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    data, cached = synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    assert cached is True
    assert data.shape == (4,)
    assert calls == 1


def test_synthesize_chunk_invalidates_on_text_change(tmp_path: Path) -> None:
    calls: list[str] = []

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        calls.append(chunk)
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    _, cached = synthesis.synthesize_chunk(part, "Salut.", generate, 24000)
    assert cached is False
    assert calls == ["Bonjour.", "Salut."]


def test_synthesize_chunk_invalidates_on_cache_key_change(tmp_path: Path) -> None:
    calls = 0

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        nonlocal calls
        calls += 1
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000, cache_key="voice=a")
    _, cached = synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000, cache_key="voice=b")
    assert cached is False
    assert calls == 2


def test_synthesize_chunk_regenerates_without_key_file(tmp_path: Path) -> None:
    calls = 0

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        nonlocal calls
        calls += 1
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    part.with_suffix(".key").unlink()
    _, cached = synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    assert cached is False
    assert calls == 2


def test_cache_signature_changes_with_parameters() -> None:
    assert synthesis.cache_signature(model="a") != synthesis.cache_signature(model="b")
    assert synthesis.cache_signature(model="a", voice=None) == synthesis.cache_signature(model="a", voice=None)


def test_synthesize_chunk_overwrite_regenerates(tmp_path: Path) -> None:
    calls = 0

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        nonlocal calls
        calls += 1
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    _, cached = synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000, overwrite=True)
    assert cached is False
    assert calls == 2


def test_synthesize_chunk_regenerates_wrong_sample_rate(tmp_path: Path) -> None:
    calls = 0

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        nonlocal calls
        calls += 1
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    sf.write(part, np.zeros(4, dtype=np.float32), 16000)
    _, cached = synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    assert cached is False
    assert calls == 2


def test_synthesize_chunk_regenerates_stereo_cache(tmp_path: Path) -> None:
    calls = 0

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        nonlocal calls
        calls += 1
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    sf.write(part, np.zeros((4, 2), dtype=np.float32), 24000)
    _, cached = synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    assert cached is False
    assert calls == 2


def test_synthesize_chunk_regenerates_empty_cache(tmp_path: Path) -> None:
    calls = 0

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        nonlocal calls
        calls += 1
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    with sf.SoundFile(part, "w", samplerate=24000, channels=1):
        pass
    _, cached = synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    assert cached is False
    assert calls == 2


def test_synthesize_chunk_failed_write_preserves_existing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        return np.ones(4, dtype=np.float32)

    part = tmp_path / "0001.wav"
    synthesis.synthesize_chunk(part, "Bonjour.", generate, 24000)
    before, _ = sf.read(part, dtype="float32")

    def fail_write(*args: object, **kwargs: object) -> None:
        del args, kwargs
        raise RuntimeError("disk full")

    monkeypatch.setattr(sf, "write", fail_write)
    with pytest.raises(RuntimeError, match="disk full"):
        synthesis.synthesize_chunk(part, "Salut.", generate, 24000)
    after, _ = sf.read(part, dtype="float32")
    assert np.array_equal(before, after)
    assert sorted(path.name for path in tmp_path.iterdir()) == ["0001.key", "0001.wav"]


def test_synthesize_chunk_max_tokens_override(tmp_path: Path) -> None:
    seen: list[int] = []

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        seen.append(max_tokens)
        return np.ones(4, dtype=np.float32)

    synthesis.synthesize_chunk(tmp_path / "0001.wav", "Bonjour.", generate, 24000, max_tokens=512)
    assert seen == [512]


def test_synthesize_chunk_rejects_non_positive_max_tokens(tmp_path: Path) -> None:
    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        return np.ones(4, dtype=np.float32)

    with pytest.raises(ValueError, match="max_tokens"):
        synthesis.synthesize_chunk(tmp_path / "0001.wav", "Bonjour.", generate, 24000, max_tokens=0)


def test_synthesize_chunk_rejects_empty_audio(tmp_path: Path) -> None:
    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        return np.zeros(0, dtype=np.float32)

    with pytest.raises(synthesis.EmptyAudioError, match="empty audio"):
        synthesis.synthesize_chunk(tmp_path / "0001.wav", "Bonjour.", generate, 24000)


def test_normalize_peak_scales_both_directions() -> None:
    quiet = synthesis.normalize_peak(np.full(4, 0.5, dtype=np.float32))
    loud = synthesis.normalize_peak(np.full(4, 2.0, dtype=np.float32))
    silent = synthesis.normalize_peak(np.zeros(4, dtype=np.float32))
    assert np.isclose(np.max(np.abs(quiet)), 0.99)
    assert np.isclose(np.max(np.abs(loud)), 0.99)
    assert np.all(silent == 0)


def test_write_wav_atomic_preserves_existing_on_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    output = tmp_path / "book.wav"
    synthesis.write_wav_atomic(output, np.ones(4, dtype=np.float32), 24000)
    before, _ = sf.read(output, dtype="float32")

    def fail_write(*args: object, **kwargs: object) -> None:
        del args, kwargs
        raise RuntimeError("disk full")

    monkeypatch.setattr(sf, "write", fail_write)
    with pytest.raises(RuntimeError, match="disk full"):
        synthesis.write_wav_atomic(output, np.zeros(4, dtype=np.float32), 24000)
    after, _ = sf.read(output, dtype="float32")
    assert np.array_equal(before, after)
    assert sorted(path.name for path in tmp_path.iterdir()) == ["book.wav"]


def test_concat_chunks_inserts_pause() -> None:
    first = np.ones(10, dtype=np.float32)
    second = np.full(20, 2.0, dtype=np.float32)
    out = synthesis.concat_chunks(
        [(first, False), (second, False)],
        sample_rate=10,
        pause_seconds=1.0,
        paragraph_pause_seconds=2.0,
    )
    assert out.shape == (40,)
    assert np.all(out[10:20] == 0)


def test_concat_chunks_inserts_paragraph_pause() -> None:
    first = np.ones(10, dtype=np.float32)
    second = np.full(20, 2.0, dtype=np.float32)
    out = synthesis.concat_chunks(
        [(first, False), (second, True)],
        sample_rate=10,
        pause_seconds=1.0,
        paragraph_pause_seconds=2.0,
    )
    assert out.shape == (50,)
    assert np.all(out[10:30] == 0)


def test_concat_chunks_single_and_empty() -> None:
    single = np.ones(10, dtype=np.float32)
    assert synthesis.concat_chunks([(single, False)], 10, 1.0, 2.0).shape == (10,)
    assert synthesis.concat_chunks([], 10, 1.0, 2.0).shape == (0,)
