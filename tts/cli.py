"""Command line interface for long-form Qwen3-TTS on Apple Silicon (MLX).

Splits a text file into sentence-sized chunks, synthesizes each chunk with one
loaded model, caches chunk wavs for resume/repair, then concatenates everything
into a single wav file.

Examples:
    # Preset voice + emotion (CustomVoice model)
    python -m tts book.md --model models/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit \
        --voice Ryan --instruct "Calm, warm narration." --lang french

    # Voice clone (Base model)
    python -m tts book.md --model models/Qwen3-TTS-12Hz-1.7B-Base-8bit \
        --ref-audio ref.wav --ref-text "Exact transcript of ref.wav." --lang french

    # Voice design (VoiceDesign model)
    python -m tts book.md --model models/Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit \
        --instruct "French female voice, 40, warm, slow pace." --lang french

    # Supported languages: french, english, spanish, portuguese (aliases fr, en, es, pt, pt-br)
"""

from __future__ import annotations

import argparse
import hashlib
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

from .synthesis import (
    EmptyAudioError,
    cache_signature,
    concat_chunks,
    load_reference,
    normalize_peak,
    synthesize_chunk,
    write_wav_atomic,
)
from .text import (
    accent_warning,
    expand_spoken_forms,
    normalize,
    normalize_language,
    split_chunks,
)


def load_tts_model(model_path: str) -> Any:
    from mlx_audio.tts.utils import load_model

    return load_model(model_path)


def file_fingerprint(path: str | None) -> str | None:
    if not path:
        return None
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while block := handle.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Long-form TTS with Qwen3-TTS (MLX).")
    parser.add_argument("input", type=Path, help="Input text or markdown file.")
    parser.add_argument("-o", "--output", type=Path, help="Output wav (default: alongside input).")
    parser.add_argument("--model", required=True, help="Local model dir or HF repo id.")
    parser.add_argument(
        "--lang",
        default="auto",
        help="Language: auto, french, english, spanish, portuguese, or aliases fr, en, es, pt, pt-br (default: auto).",
    )
    parser.add_argument("--voice", help="Preset speaker for CustomVoice models.")
    parser.add_argument("--instruct", help="Style (CustomVoice) or voice description (VoiceDesign).")
    parser.add_argument("--ref-audio", help="Reference audio for cloning (Base model).")
    parser.add_argument("--ref-text", help="Transcript of the reference audio.")
    parser.add_argument("--chunk-chars", type=int, default=320, help="Target chunk size in characters.")
    parser.add_argument("--hard-max", type=int, default=600, help="Hard limit for one chunk.")
    parser.add_argument("--pause", type=float, default=0.45, help="Pause between chunks, seconds.")
    parser.add_argument("--paragraph-pause", type=float, default=0.9, help="Pause at paragraph breaks.")
    parser.add_argument("--temperature", type=float, default=None, help="Sampling temperature override (never 0).")
    parser.add_argument(
        "--max-tokens", type=int, default=None, help="Max codec tokens per chunk (default: auto from length)."
    )
    parser.add_argument("--work-dir", type=Path, help="Chunk cache dir (default: <output>.parts).")
    parser.add_argument("--overwrite", action="store_true", help="Regenerate existing chunks.")
    parser.add_argument(
        "--say-numbers",
        action="store_true",
        help="Spell emails, phone numbers, ordinals and numbers in the selected language before synthesis.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Only print the chunk plan.")
    args = parser.parse_args()

    if args.temperature is not None and (not math.isfinite(args.temperature) or args.temperature <= 0):
        print(
            "error: --temperature must be finite and greater than zero. "
            "Zero makes this model loop; use the default (0.9) or 0.6-1.0.",
            file=sys.stderr,
        )
        return 1
    if args.max_tokens is not None and args.max_tokens <= 0:
        print("error: --max-tokens must be greater than zero.", file=sys.stderr)
        return 1
    if args.chunk_chars <= 0:
        print("error: --chunk-chars must be greater than zero.", file=sys.stderr)
        return 1
    if args.hard_max <= 0:
        print("error: --hard-max must be greater than zero.", file=sys.stderr)
        return 1
    if args.pause < 0:
        print("error: --pause must be non-negative.", file=sys.stderr)
        return 1
    if args.paragraph_pause < 0:
        print("error: --paragraph-pause must be non-negative.", file=sys.stderr)
        return 1
    if not args.input.is_file():
        print(f"error: input not found: {args.input}", file=sys.stderr)
        return 1
    if args.ref_audio and not args.ref_text:
        print("error: --ref-audio requires --ref-text (ICL cloning).", file=sys.stderr)
        return 1
    if args.ref_text and not args.ref_audio:
        print("error: --ref-text requires --ref-audio.", file=sys.stderr)
        return 1
    if args.ref_audio:
        if args.voice or args.instruct:
            print("error: cannot combine --ref-audio with --voice or --instruct.", file=sys.stderr)
            return 1
        if not Path(args.ref_audio).is_file():
            print(f"error: reference audio not found: {args.ref_audio}", file=sys.stderr)
            return 1
    try:
        lang = normalize_language(args.lang)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.say_numbers and lang == "auto":
        print(
            "error: --say-numbers requires an explicit --lang (french, english, spanish, or portuguese).",
            file=sys.stderr,
        )
        return 1

    text = normalize(args.input.read_text(encoding="utf-8"))
    if args.say_numbers:
        text = expand_spoken_forms(text, lang)
    warning = accent_warning(text, lang)
    if warning:
        print(warning, file=sys.stderr)
    chunks = split_chunks(text, args.chunk_chars, args.hard_max)
    if not chunks:
        print("error: no text to synthesize.", file=sys.stderr)
        return 1

    total_chars = sum(len(c) for c, _ in chunks)
    print(f"{len(chunks)} chunks, {total_chars} characters, {total_chars / 900:.1f} min est. audio")

    if args.dry_run:
        for i, (chunk, para) in enumerate(chunks, 1):
            print(f"[{i:03d}] {'(para) ' if para else ''}{chunk}")
        return 0

    output = args.output or args.input.with_suffix(".wav")
    output.parent.mkdir(parents=True, exist_ok=True)
    work_dir = args.work_dir or output.with_suffix(".parts")
    work_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    model = load_tts_model(args.model)
    sample_rate = int(getattr(model, "sample_rate", 24000))
    model_type = getattr(model.config, "tts_model_type", "base")
    ref = load_reference(args.ref_audio, sample_rate)
    cache_key = cache_signature(
        model=args.model,
        model_type=model_type,
        sample_rate=sample_rate,
        lang=lang,
        voice=args.voice,
        instruct=args.instruct,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        ref_audio=file_fingerprint(args.ref_audio),
        ref_text=args.ref_text if ref is not None else None,
    )
    print(f"model={model_type} sample_rate={sample_rate} load={time.time() - t0:.1f}s")

    def generate_chunk(chunk: str, max_tokens: int) -> np.ndarray:
        results = list(
            model.generate(
                text=chunk,
                voice=args.voice,
                instruct=args.instruct,
                lang_code=lang,
                ref_audio=ref,
                ref_text=args.ref_text if ref is not None else None,
                temperature=args.temperature,
                max_tokens=max_tokens,
            )
        )
        pieces = [np.asarray(r.audio, dtype=np.float32).reshape(-1) for r in results]
        non_empty = [piece for piece in pieces if piece.size]
        return np.concatenate(non_empty) if non_empty else np.zeros(0, np.float32)

    synthesized: list[tuple[np.ndarray, bool]] = []
    audio_seconds = 0.0
    compute_seconds = 0.0

    for i, (chunk, para_break) in enumerate(chunks, 1):
        part = work_dir / f"{i:04d}.wav"
        start = time.time()
        try:
            data, cached = synthesize_chunk(
                part,
                chunk,
                generate_chunk,
                sample_rate,
                overwrite=args.overwrite,
                max_tokens=args.max_tokens,
                cache_key=cache_key,
            )
        except EmptyAudioError:
            print(f"error: empty audio for chunk {i}", file=sys.stderr)
            return 1
        except ValueError as exc:
            print(f"error: synthesis failed for chunk {i}: {exc}", file=sys.stderr)
            return 1
        elapsed = time.time() - start
        if cached:
            print(f"[{i:03d}/{len(chunks)}] cached {data.size / sample_rate:5.1f}s")
        else:
            audio_seconds += data.size / sample_rate
            compute_seconds += elapsed
            rtf = (data.size / sample_rate) / elapsed if elapsed else 0.0
            done = audio_seconds / max(compute_seconds, 1e-9)
            expected = max(4.0, len(chunk) / 13.0)
            if data.size / sample_rate > 3 * expected:
                print(
                    f"warning: chunk {i} produced {data.size / sample_rate:.0f}s for "
                    f"{len(chunk)} chars (expected ~{expected:.0f}s): possible runaway loop.",
                    file=sys.stderr,
                )
            print(
                f"[{i:03d}/{len(chunks)}] {len(chunk):4d}ch -> {data.size / sample_rate:5.1f}s "
                f"in {elapsed:5.1f}s (rtf {rtf:.2f}x, run avg {done:.2f}x)"
            )
        synthesized.append((data, para_break))

    full = concat_chunks(synthesized, sample_rate, args.pause, args.paragraph_pause)
    full = normalize_peak(full)
    write_wav_atomic(output, full, sample_rate)
    print(f"wrote {output} ({full.size / sample_rate / 60:.1f} min, {sample_rate} Hz)")
    if compute_seconds:
        avg_rtf = audio_seconds / compute_seconds
        print(f"compute {compute_seconds:.1f}s for {audio_seconds:.1f}s audio (avg rtf {avg_rtf:.2f}x)")
    return 0
