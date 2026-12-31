"""Synthesis cache, token caps, reference loading, and audio concatenation."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf


class EmptyAudioError(ValueError):
    """Raised when synthesis produces no audio samples."""


def load_reference(path: str | None, sample_rate: int) -> Any:
    if not path:
        return None
    from mlx_audio.tts.models.qwen3_tts.qwen3_tts import load_audio

    return load_audio(path, sample_rate=sample_rate)


def cache_signature(**parameters: object) -> str:
    """Return a stable fingerprint for synthesis parameters that affect audio."""
    payload = json.dumps(parameters, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def chunk_cache_key(chunk: str, sample_rate: int, max_tokens: int, cache_key: str | None = None) -> str:
    payload = "\0".join(
        [
            "v1",
            str(sample_rate),
            str(max_tokens),
            cache_key or "",
            chunk,
        ]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def chunk_token_cap(chunk: str) -> int:
    """Maximum codec tokens for one chunk.

    Codec runs at 12.5 tokens/s and speech is roughly 13 to 15 chars/s,
    so a chunk needs roughly len(chunk) tokens. Cap at 2.2x plus margin: prevents the
    degenerate loops that emit minutes of audio from one sentence.
    """
    return max(128, int(len(chunk) * 2.2) + 64)


def _atomic_write(path: Path, write: Callable[[Path], None]) -> None:
    descriptor, temp_name = tempfile.mkstemp(prefix=f".{path.stem}.", suffix=path.suffix, dir=path.parent)
    os.close(descriptor)
    temp_path = Path(temp_name)
    try:
        write(temp_path)
        os.replace(temp_path, path)
    except BaseException:
        temp_path.unlink(missing_ok=True)
        raise


def _read_cached_chunk(part: Path, sample_rate: int) -> np.ndarray | None:
    try:
        info = sf.info(part)
        if info.samplerate != sample_rate or info.channels != 1:
            return None
        data, _ = sf.read(part, dtype="float32")
    except (RuntimeError, ValueError):
        return None
    flat = np.asarray(data, dtype=np.float32).reshape(-1)
    return flat if flat.size else None


def synthesize_chunk(
    part: Path,
    chunk: str,
    generate_chunk: Callable[[str, int], np.ndarray],
    sample_rate: int,
    overwrite: bool = False,
    max_tokens: int | None = None,
    cache_key: str | None = None,
) -> tuple[np.ndarray, bool]:
    """Return chunk audio from cache or generator, writing the cache file."""
    if max_tokens is not None and max_tokens <= 0:
        raise ValueError("max_tokens must be greater than zero")
    cap = chunk_token_cap(chunk) if max_tokens is None else max_tokens
    key = chunk_cache_key(chunk, sample_rate, cap, cache_key)
    key_path = part.with_suffix(".key")
    if part.exists() and key_path.is_file() and key_path.read_text(encoding="utf-8").strip() == key and not overwrite:
        cached = _read_cached_chunk(part, sample_rate)
        if cached is not None:
            return cached, True
    data = np.asarray(generate_chunk(chunk, cap), dtype=np.float32).reshape(-1)
    if not data.size:
        raise EmptyAudioError(f"empty audio for chunk: {part.name}")

    def write_wav(temp: Path) -> None:
        sf.write(temp, data, sample_rate, subtype="PCM_16")

    def write_key(temp: Path) -> None:
        temp.write_text(f"{key}\n", encoding="utf-8")

    _atomic_write(part, write_wav)
    _atomic_write(key_path, write_key)
    return data, False


def normalize_peak(audio: np.ndarray, target: float = 0.99) -> np.ndarray:
    """Scale audio so the absolute peak equals target when audio is not silent."""
    if not audio.size:
        return audio
    peak = float(np.max(np.abs(audio)))
    if peak <= 0 or not np.isfinite(peak):
        return audio
    return np.asarray(audio * (target / peak), dtype=np.float32)


def write_wav_atomic(path: Path, audio: np.ndarray, sample_rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    def write(temp: Path) -> None:
        sf.write(temp, audio, sample_rate, subtype="PCM_16")

    _atomic_write(path, write)


def concat_chunks(
    chunks: list[tuple[np.ndarray, bool]],
    sample_rate: int,
    pause_seconds: float,
    paragraph_pause_seconds: float,
) -> np.ndarray:
    """Concatenate chunk audio with inter-chunk and paragraph pauses."""
    pause = np.zeros(int(pause_seconds * sample_rate), dtype=np.float32)
    para_pause = np.zeros(int(paragraph_pause_seconds * sample_rate), dtype=np.float32)
    segments: list[np.ndarray] = []
    for data, para_break in chunks:
        if segments:
            segments.append(para_pause if para_break else pause)
        segments.append(data)
    if not segments:
        return np.zeros(0, dtype=np.float32)
    return np.concatenate(segments)
