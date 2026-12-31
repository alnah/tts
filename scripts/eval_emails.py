#!/usr/bin/env python3
"""Golden evaluation for spoken forms: text checks and optional audio/ASR checks."""

from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tts.synthesis import chunk_token_cap, load_reference  # noqa: E402
from tts.text import expand_spoken_forms, normalize_language  # noqa: E402

DEFAULT_DATASET = ROOT / "evals" / "emails.jsonl"


def load_cases(path: Path) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
        for key in ("id", "input", "expected_spoken", "required_terms"):
            if key not in case:
                raise ValueError(f"{path}:{line_number}: missing {key}")
        cases.append(case)
    return cases


def normalize_transcript(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.lower())
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    cleaned = "".join(ch if ch.isalnum() else " " for ch in stripped)
    return " ".join(cleaned.split())


def missing_terms(transcript: str, required_terms: list[str]) -> list[str]:
    normalized = normalize_transcript(transcript)
    return [term for term in required_terms if normalize_transcript(term) not in normalized]


def run_text(cases: list[dict[str, Any]], lang: str = "french") -> dict[str, Any]:
    results = []
    for case in cases:
        spoken = expand_spoken_forms(case["input"], lang)
        missing = missing_terms(spoken, case["required_terms"])
        passed = spoken == case["expected_spoken"] and not missing
        results.append(
            {
                "id": case["id"],
                "input": case["input"],
                "expected_spoken": case["expected_spoken"],
                "spoken": spoken,
                "missing_terms": missing,
                "passed": passed,
            }
        )
        status = "PASS" if passed else "FAIL"
        print(f"[text] {status} {case['id']}: {spoken}")
    passed_count = sum(1 for result in results if result["passed"])
    return {"mode": "text", "passed": passed_count, "total": len(results), "results": results}


def concat_audio_pieces(items: list[Any]) -> Any:
    pieces = [np.asarray(item.audio, dtype=np.float32).reshape(-1) for item in items]
    non_empty = [piece for piece in pieces if piece.size]
    if not non_empty:
        raise ValueError("empty audio")
    return np.concatenate(non_empty)


def run_audio(
    cases: list[dict[str, Any]],
    model_path: str,
    ref_audio: Path,
    ref_text: str,
    asr_model: str,
    output_dir: Path,
    lang: str = "french",
) -> dict[str, Any]:
    import soundfile as sf
    from mlx_audio.stt.utils import load_model as load_stt_model
    from mlx_audio.tts.utils import load_model

    tts = load_model(model_path)
    sample_rate = int(getattr(tts, "sample_rate", 24000))
    ref = load_reference(str(ref_audio), sample_rate)
    asr = load_stt_model(asr_model)
    output_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for case in cases:
        spoken = expand_spoken_forms(case["input"], lang)
        results_gen = list(
            tts_generate(
                tts,
                spoken,
                ref,
                ref_text,
                chunk_token_cap(spoken),
                lang,
            )
        )
        try:
            audio = concat_audio_pieces(results_gen)
        except ValueError as exc:
            raise ValueError(f"{case['id']}: {exc}") from exc
        wav_path = output_dir / f"{case['id']}.wav"
        sf.write(wav_path, audio, sample_rate, subtype="PCM_16")
        transcript = str(asr.generate(str(wav_path)).text)
        missing = missing_terms(transcript, case["required_terms"])
        passed = not missing
        results.append(
            {
                "id": case["id"],
                "input": case["input"],
                "spoken": spoken,
                "transcript": transcript,
                "missing_terms": missing,
                "passed": passed,
            }
        )
        status = "PASS" if passed else "FAIL"
        print(f"[audio] {status} {case['id']}: {transcript}")
    passed_count = sum(1 for result in results if result["passed"])
    return {"mode": "audio", "passed": passed_count, "total": len(results), "results": results}


def tts_generate(tts: Any, spoken: str, ref: Any, ref_text: str, max_tokens: int, lang: str = "french") -> Any:
    return tts.generate(
        text=spoken,
        voice=None,
        instruct=None,
        lang_code=lang,
        ref_audio=ref,
        ref_text=ref_text if ref is not None else None,
        temperature=None,
        max_tokens=max_tokens,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Golden evaluation for spoken forms and emails.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--lang", default="french", help="Spoken-form language (default: french).")
    parser.add_argument("--audio", action="store_true", help="Also synthesize and transcribe with ASR.")
    parser.add_argument("--model", default="models/Qwen3-TTS-12Hz-1.7B-Base-8bit")
    parser.add_argument("--ref-audio", type=Path, default=ROOT / "ref" / "marius_ref.wav")
    parser.add_argument("--ref-text", default=None)
    parser.add_argument("--asr-model", default="mlx-community/parakeet-tdt-0.6b-v3")
    parser.add_argument("--threshold", type=float, default=None)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "out" / "eval")
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    cases = load_cases(args.dataset)
    if args.limit is not None:
        cases = cases[: args.limit]
    if not cases:
        print("error: empty dataset", file=sys.stderr)
        return 1

    lang = normalize_language(args.lang)
    report = run_text(cases, lang)
    text_threshold = 1.0
    text_score = report["passed"] / report["total"]
    print(f"text score: {report['passed']}/{report['total']} = {text_score:.2f}")
    ok = text_score >= text_threshold

    if args.audio:
        ref_text = args.ref_text
        if ref_text is None:
            ref_text_path = args.ref_audio.with_suffix(".txt")
            if not ref_text_path.is_file():
                print(f"error: missing ref transcript: {ref_text_path}", file=sys.stderr)
                return 1
            ref_text = ref_text_path.read_text(encoding="utf-8").strip()
        audio_report = run_audio(
            cases,
            args.model,
            args.ref_audio,
            ref_text,
            args.asr_model,
            args.output_dir,
            lang,
        )
        threshold = args.threshold if args.threshold is not None else 0.6
        audio_score = audio_report["passed"] / audio_report["total"]
        print(
            f"audio score: {audio_report['passed']}/{audio_report['total']} = "
            f"{audio_score:.2f} (threshold {threshold:.2f})"
        )
        ok = ok and audio_score >= threshold
        report = {"text": report, "audio": audio_report, "threshold": threshold}

    if args.report is not None:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
