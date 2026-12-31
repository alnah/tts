from pathlib import Path

import numpy as np
import pytest

from tts import synthesis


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


def test_synthesize_chunk_max_tokens_override(tmp_path: Path) -> None:
    seen: list[int] = []

    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        seen.append(max_tokens)
        return np.ones(4, dtype=np.float32)

    synthesis.synthesize_chunk(tmp_path / "0001.wav", "Bonjour.", generate, 24000, max_tokens=512)
    assert seen == [512]


def test_synthesize_chunk_rejects_empty_audio(tmp_path: Path) -> None:
    def generate(chunk: str, max_tokens: int) -> np.ndarray:
        return np.zeros(0, dtype=np.float32)

    with pytest.raises(ValueError, match="empty audio"):
        synthesis.synthesize_chunk(tmp_path / "0001.wav", "Bonjour.", generate, 24000)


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
