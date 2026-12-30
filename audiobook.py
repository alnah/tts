#!/usr/bin/env python3
"""Long-form TTS for Qwen3-TTS on Apple Silicon (MLX).

Splits a text file into sentence-sized chunks, synthesizes each chunk with one
loaded model, caches chunk wavs for resume/repair, then concatenates everything
into a single wav file.

Examples:
    # Preset voice + emotion (CustomVoice model)
    python audiobook.py book.md --model models/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit \
        --voice Ryan --instruct "Calm, warm narration." --lang french

    # Voice clone (Base model)
    python audiobook.py book.md --model models/Qwen3-TTS-12Hz-1.7B-Base-8bit \
        --ref-audio ref.wav --ref-text "Exact transcript of ref.wav." --lang french

    # Voice design (VoiceDesign model)
    python audiobook.py book.md --model models/Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit \
        --instruct "French female voice, 40, warm, slow pace." --lang french
"""

from __future__ import annotations

import argparse
import re
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf

# Sentence boundary: keep the delimiter with the sentence.
SENTENCE_RE = re.compile(r"[^.!?\u2026]+[.!?\u2026]+[\"'\u00bb)\]]*|[^.!?\u2026]+$")
LIST_PREFIX_RE = re.compile(r"^\s*(?:[-*+\u2022]|\d+[.)])\s+")
MARKDOWN_RE = re.compile(r"[*_`#>]+")
DIACRITICS_RE = re.compile(r"[\u00e0-\u00ff\u0153\u00c0-\u0178]")
FRENCH_WORDS_RE = re.compile(
    r"\b(?:le|la|les|de|des|du|et|est|un|une|dans|pour|que|qui|pas|avec|sur|au|aux|ce|cette|il|elle)\b",
    re.IGNORECASE,
)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?:\+33|0033|0)[\s.-]?\d(?:[\s.-]?\d){8}\b")
POSTAL_RE = re.compile(r"(?<![\d.,])\d{5}(?![\d.,])")
ORDINAL_RE = re.compile(r"\b(\d+)(?:er|re|e|eme|ème)\b", re.IGNORECASE)
DECIMAL_RE = re.compile(r"(?<!\d)(\d+),(\d+)(?!\d)")
INTEGER_RE = re.compile(r"(?<![\d.,])\d+(?!\d|[.,]\d|[a-zA-Z\u00e0-\u00ff])")

_UNITS = [
    "zéro",
    "un",
    "deux",
    "trois",
    "quatre",
    "cinq",
    "six",
    "sept",
    "huit",
    "neuf",
    "dix",
    "onze",
    "douze",
    "treize",
    "quatorze",
    "quinze",
    "seize",
    "dix-sept",
    "dix-huit",
    "dix-neuf",
]
_TENS = {20: "vingt", 30: "trente", 40: "quarante", 50: "cinquante", 60: "soixante"}


def _fr_below_100(n: int) -> str:
    if n < 20:
        return _UNITS[n]
    if n < 70:
        tens, unit = divmod(n, 10)
        base = _TENS[tens * 10]
        if unit == 0:
            return base
        if unit == 1:
            return f"{base} et un"
        return f"{base}-{_UNITS[unit]}"
    if n < 80:
        rest = n - 60
        if rest == 11:
            return "soixante et onze"
        return f"soixante-{_fr_below_100(rest) if rest < 20 else _fr_below_100(rest)}"
    rest = n - 80
    if rest == 0:
        return "quatre-vingts"
    return f"quatre-vingt-{_fr_below_100(rest)}"


def _fr_below_1000(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    parts = []
    if hundreds:
        parts.append("cent" if hundreds == 1 else f"{_UNITS[hundreds]} cent")
        if rest == 0 and hundreds > 1:
            parts[-1] = f"{parts[-1]}s"
    if rest:
        parts.append(_fr_below_100(rest))
    return " ".join(parts)


def fr_number(n: int) -> str:
    """Spell an integer in French (0 to 999,999,999)."""
    if n < 0:
        return f"moins {fr_number(-n)}"
    if n == 0:
        return "zéro"
    if n < 1000:
        return _fr_below_1000(n)
    for value, label in ((1_000_000_000, "milliard"), (1_000_000, "million"), (1000, "mille")):
        if n >= value:
            count, rest = divmod(n, value)
            head = "" if (value == 1000 and count == 1) else f"{fr_number(count)} "
            word = label if count == 1 or value == 1000 else f"{label}s"
            if value == 1000:
                word = "mille"
            tail = f" {fr_number(rest)}" if rest else ""
            return f"{head}{word}{tail}".strip()
    return _fr_below_1000(n)


def fr_ordinal(n: int) -> str:
    """Spell an ordinal in French: 1 -> premier, 5 -> cinquième, 21 -> vingt et unième."""
    if n == 1:
        return "premier"
    words = fr_number(n)
    if words.endswith("cinq"):
        return f"{words[:-4]}cinquième"
    if words.endswith("neuf"):
        return f"{words[:-4]}neuvième"
    if words.endswith("vingts"):
        return f"{words[:-1]}ième"
    if words.endswith("et un"):
        return f"{words}ième"
    if words.endswith("un"):
        return f"{words[:-2]}unième"
    if words.endswith("e"):
        return f"{words[:-1]}ième"
    return f"{words}ième"


def say_digits(digits: str) -> str:
    """Read digits one by one, as for postal codes."""
    return " ".join(_UNITS[int(d)] for d in digits if d.isdigit())


def say_phone(digits: str) -> str:
    """Read a phone number in pairs: 06 12 34 56 78 -> zéro six, douze, ..."""
    if len(digits) < 8:
        return say_digits(digits)
    lead = ""
    if len(digits) % 2:
        lead, digits = _UNITS[int(digits[0])], digits[1:]
    pairs = [digits[i : i + 2] for i in range(0, len(digits), 2)]
    spoken = [f"zéro {_UNITS[int(pair[1])]}" if pair[0] == "0" else fr_number(int(pair)) for pair in pairs]
    if lead:
        spoken.insert(0, lead)
    return ", ".join(spoken)


def expand_spoken_forms(text: str) -> str:
    """Rewrite emails, phone numbers and integers into spoken French.

    Qwen3-TTS reads raw punctuation inconsistently: "marius.dupont@example.com"
    loses the at-sign, "+33" becomes the literal word "plus". Spelling things
    out is the reliable path.
    """

    def email(match: re.Match[str]) -> str:
        local, _, domain = match.group(0).partition("@")
        local = local.replace(".", " point ").replace("_", " tiret bas ").replace("-", " tiret ")
        domain = domain.replace(".", " point ").replace("-", " tiret ")
        return f"{local} arobase {domain}"

    def phone(match: re.Match[str]) -> str:
        digits = re.sub(r"\D", "", match.group(0))
        if digits.startswith("0033"):
            digits = digits[2:]
        if digits.startswith("33") and len(digits) > 9:
            return f"plus trente-trois, {say_phone(digits[2:])}"
        return say_phone(digits)

    def postal(match: re.Match[str]) -> str:
        return say_digits(match.group(0))

    def integer(match: re.Match[str]) -> str:
        value = match.group(0)
        if len(value) > 9:
            return say_digits(value)
        return fr_number(int(value))

    def ordinal(match: re.Match[str]) -> str:
        return fr_ordinal(int(match.group(1)))

    def decimal(match: re.Match[str]) -> str:
        return f"{fr_number(int(match.group(1)))} virgule {say_digits(match.group(2))}"

    text = EMAIL_RE.sub(email, text)
    text = PHONE_RE.sub(phone, text)
    text = POSTAL_RE.sub(postal, text)
    text = ORDINAL_RE.sub(ordinal, text)
    text = DECIMAL_RE.sub(decimal, text)
    text = INTEGER_RE.sub(integer, text)
    return re.sub(r"\s+", " ", text).strip()


def normalize(text: str) -> str:
    """Strip markdown noise and collapse whitespace, keeping paragraph breaks."""
    lines: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            if lines and lines[-1] != "":
                lines.append("")
            continue
        line = LIST_PREFIX_RE.sub("", line)
        line = MARKDOWN_RE.sub("", line)
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


def accent_warning(text: str) -> str | None:
    """Flag French text stripped of diacritics.

    Qwen3-TTS pronounces exactly what it reads, so an ASCII-only file makes it
    say "mouille" instead of "mouillé". Cheap guard against mangled inputs.
    """
    if len(text) < 200:
        return None
    if DIACRITICS_RE.search(text):
        return None
    french_hits = len(FRENCH_WORDS_RE.findall(text))
    if french_hits < 20:
        return None
    return (
        "warning: input has French function words but zero diacritics; "
        "pronunciation will follow the raw spelling (mouille, charge, brule). "
        "Check that the source file is UTF-8 with real accents."
    )


def split_chunks(text: str, target: int, hard_max: int) -> list[tuple[str, bool]]:
    """Group sentences into chunks of about `target` characters.

    Returns a list of (chunk_text, paragraph_break_before) tuples.
    """
    chunks: list[tuple[str, bool]] = []
    pending_para_break = False
    for paragraph in text.split("\n"):
        paragraph = paragraph.strip()
        if not paragraph:
            if chunks:
                pending_para_break = True
            continue
        para_flag = pending_para_break
        pending_para_break = False
        sentences = [s.strip() for s in SENTENCE_RE.findall(paragraph) if s.strip()]
        buf = ""
        for sentence in sentences:
            # A single very long sentence is hard-split on commas, then on spaces.
            pieces = [sentence]
            if len(sentence) > hard_max:
                pieces = [p.strip() for p in re.split(r"(?<=,)\s+", sentence) if p.strip()]
            for piece in pieces:
                if len(piece) > hard_max:
                    words = piece.split()
                    cur = ""
                    pieces2 = []
                    for w in words:
                        if cur and len(cur) + len(w) + 1 > hard_max:
                            pieces2.append(cur)
                            cur = w
                        else:
                            cur = f"{cur} {w}".strip()
                    if cur:
                        pieces2.append(cur)
                    pieces = [p for p in pieces if p != piece] + pieces2
            for piece in pieces:
                if buf and len(buf) + len(piece) + 1 > target:
                    chunks.append((buf, para_flag))
                    para_flag = False
                    buf = piece
                else:
                    buf = f"{buf} {piece}".strip() if buf else piece
        if buf:
            chunks.append((buf, para_flag))
    return chunks


def load_reference(path: str | None, sample_rate: int) -> Any:
    if not path:
        return None
    from mlx_audio.tts.models.qwen3_tts.qwen3_tts import load_audio

    return load_audio(path, sample_rate=sample_rate)


def chunk_token_cap(chunk: str) -> int:
    """Maximum codec tokens for one chunk.

    Codec runs at 12.5 tokens/s and French speech is ~13 chars/s, so a chunk
    needs roughly len(chunk) tokens. Cap at 2.2x plus margin: prevents the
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
) -> tuple[np.ndarray, bool]:
    """Return chunk audio from cache or generator, writing the cache file."""
    if part.exists() and not overwrite:
        data, _ = sf.read(part, dtype="float32")
        return np.asarray(data, dtype=np.float32).reshape(-1), True
    cap = max_tokens or chunk_token_cap(chunk)
    data = np.asarray(generate_chunk(chunk, cap), dtype=np.float32).reshape(-1)
    if not data.size:
        raise ValueError(f"empty audio for chunk: {part.name}")
    sf.write(part, data, sample_rate, subtype="PCM_16")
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Long-form TTS with Qwen3-TTS (MLX).")
    parser.add_argument("input", type=Path, help="Input text or markdown file.")
    parser.add_argument("-o", "--output", type=Path, help="Output wav (default: alongside input).")
    parser.add_argument("--model", required=True, help="Local model dir or HF repo id.")
    parser.add_argument("--lang", default="auto", help="Language code, e.g. french (default: auto).")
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
        help="Spell emails, phone numbers and integers in French before synthesis.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Only print the chunk plan.")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"error: input not found: {args.input}", file=sys.stderr)
        return 1
    if args.ref_audio and not args.ref_text:
        print("error: --ref-audio requires --ref-text (ICL cloning).", file=sys.stderr)
        return 1
    if args.temperature is not None and args.temperature <= 0:
        print(
            "error: --temperature 0 makes this model loop and emit minutes of audio. Use the default (0.9) or 0.6-1.0.",
            file=sys.stderr,
        )
        return 1

    text = normalize(args.input.read_text(encoding="utf-8"))
    if args.say_numbers:
        text = expand_spoken_forms(text)
    warning = accent_warning(text)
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

    from mlx_audio.tts.utils import load_model

    t0 = time.time()
    model = load_model(args.model)
    sample_rate = int(getattr(model, "sample_rate", 24000))
    model_type = getattr(model.config, "tts_model_type", "base")
    ref = load_reference(args.ref_audio, sample_rate)
    print(f"model={model_type} sample_rate={sample_rate} load={time.time() - t0:.1f}s")

    def generate_chunk(chunk: str, max_tokens: int) -> np.ndarray:
        results = list(
            model.generate(
                text=chunk,
                voice=args.voice,
                instruct=args.instruct,
                lang_code=args.lang,
                ref_audio=ref,
                ref_text=args.ref_text if ref is not None else None,
                temperature=args.temperature,
                max_tokens=max_tokens,
            )
        )
        pieces = [np.asarray(r.audio, dtype=np.float32).reshape(-1) for r in results]
        return np.concatenate([p for p in pieces if p.size]) if pieces else np.zeros(0, np.float32)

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
            )
        except ValueError:
            print(f"error: empty audio for chunk {i}", file=sys.stderr)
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
    peak = float(np.max(np.abs(full))) if full.size else 0.0
    if peak > 0.99:
        full = full * (0.99 / peak)
    sf.write(output, full, sample_rate, subtype="PCM_16")
    print(f"wrote {output} ({full.size / sample_rate / 60:.1f} min, {sample_rate} Hz)")
    if compute_seconds:
        avg_rtf = audio_seconds / compute_seconds
        print(f"compute {compute_seconds:.1f}s for {audio_seconds:.1f}s audio (avg rtf {avg_rtf:.2f}x)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
