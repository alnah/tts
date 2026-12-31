"""Synthesis cache, token caps, reference loading, and audio concatenation."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf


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
    cap = max_tokens or chunk_token_cap(chunk)
    key = chunk_cache_key(chunk, sample_rate, cap, cache_key)
    key_path = part.with_suffix(".key")
    if part.exists() and key_path.is_file() and key_path.read_text(encoding="utf-8").strip() == key and not overwrite:
        data, _ = sf.read(part, dtype="float32")
        return np.asarray(data, dtype=np.float32).reshape(-1), True
    data = np.asarray(generate_chunk(chunk, cap), dtype=np.float32).reshape(-1)
    if not data.size:
        raise ValueError(f"empty audio for chunk: {part.name}")
    sf.write(part, data, sample_rate, subtype="PCM_16")
    key_path.write_text(f"{key}\n", encoding="utf-8")
    return data, False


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
