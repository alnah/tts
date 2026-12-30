# Qwen3-TTS local (Apple Silicon)

Local French TTS + voice cloning on Apple M5 / 32 GB, via MLX (mlx-audio 0.6.5).
No CUDA, no cloud.

## Repository map

| Path | Purpose |
| --- | --- |
| `audiobook.py` | Long-form batch driver: chunking, resume, concat, spoken forms |
| `bin/` | Stable commands: `bin/check`, `bin/format`, `bin/lint`, `bin/typecheck`, `bin/test`, `bin/build`, `bin/tdd` |
| `docs/spec.md` | Project goals, requirements, acceptance criteria |
| `docs/adr/` | Decision records |
| `docs/design/` | Design documents |
| `docs/architecture/` | Diagrams |
| `docs/quality/` | Coding, testing, review, security, improvement, audit rules |
| `docs/operations/runbook.md` | Generation, resume, repair, rollback |
| `tests/` | Unit tests for text helpers and chunk planning |
| `samples/`, `ref/` | Test inputs and reference metadata |
| `models/`, `out/`, `.venv/` | Local only, ignored by Git |

Read [AGENTS.md](AGENTS.md) before editing. Read [docs/README.md](docs/README.md) for the documentation map.

## What is installed

| Path | Content |
|---|---|
| `.venv` | Python 3.13 + `mlx-audio`, `soundfile`, `fastapi`, `uvicorn` |
| `models/Qwen3-TTS-12Hz-1.7B-Base-8bit` | voice cloning, fast (default) |
| `models/Qwen3-TTS-12Hz-1.7B-Base-bf16` | voice cloning, max fidelity |
| `models/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit` | 9 preset speakers + emotion/style instruction |
| `models/Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit` | voice created from a text description |
| `ref/*.wav` | local reference audio, ignored by Git; transcripts and metadata are tracked |
| `ref/*.txt` | reference transcripts and metadata |
| `audiobook.py` | long-form batch driver (chunking, resume, concat) |
| `samples/` | test text, `out/` generated wavs |

Weights are Apache-2.0. 24 kHz mono output. ~2.9 GB per 8-bit model, 4.2 GB for bf16.

## Measured on this machine (M5, 32 GB)

1.7B, French text with real accents, 6 chunks, 808 characters:

| Mode | Audio | Compute | RTF | Peak RAM |
|---|---|---|---|---|
| CustomVoice `Ryan` 8-bit | 61.0 s | 25.6 s | 2.38x | 5.6 GB |
| VoiceDesign 8-bit | 67.7 s | 28.5 s | 2.37x | 5.6 GB |
| Base clone 8-bit | 54.5 s | 25.6 s | 2.13x | 5.6 GB |
| Base clone bf16 | 54.8 s | 42.3 s | 1.29x | 7.4 GB |
| Marius clone 8-bit | 48.2 s | 22.2 s | 2.01x | 5.6 GB |
| Marius clone bf16 | 50.1 s | 34.7 s | 1.34x | 7.4 GB |

RTF = audio seconds per compute second, higher is better. 1 h audiobook ≈ 25 min compute at 8-bit,
≈ 47 min at bf16. Model load ~1.5 s warm, 20 s cold. Whisper-large-v3-turbo re-transcription of
all outputs is clean French with no dropped words.

8-bit vs bf16: 1.5-1.7x faster. Not A/B-verified by ear yet; ASR is clean on both, accents and
consonants included. Keep bf16 when fidelity matters, 8-bit for bulk generation.

## Usage

```bash
cd ~/workspace/tts && uv sync --group dev --extra tts && source .venv/bin/activate
```

`--extra tts` installs `mlx-audio`, Apple Silicon only. `bin/check` runs every gate.

### Clone a voice (Base)

Reference audio: 3-10 s, clean, single speaker. `--ref-text` must be the exact transcript.
Reference wav files are local assets, ignored by Git. Their transcripts and metadata live in `ref/*.txt`.

| Local ref | Content | How to obtain |
|---|---|---|
| `ref/marius_ref.wav` | Marius, French meridional male, professional, 11.6 s, loudness normalized | copy or cut from the original `reference.mp3`, see `ref/marius_ref.meta.txt` |
| `ref/voice_fr_design.wav` | royalty-free French female narrator | generate with VoiceDesign from `ref/voice_fr_design.txt` |

Regenerate the designed narrator:

```bash
python audiobook.py ref/voice_fr_design.txt \
  --model models/Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit \
  --instruct "Voix feminine francaise posee, debit lent, pour un livre audio." \
  --lang french -o ref/voice_fr_design.wav --overwrite
```

```bash
python audiobook.py book.md \
  --model models/Qwen3-TTS-12Hz-1.7B-Base-bf16 \
  --ref-audio ref/marius_ref.wav \
  --ref-text "$(cat ref/marius_ref.txt)" \
  --lang french -o out/book.wav
```

Omitting `--ref-text` falls back to speaker-embedding-only cloning (x-vector): still works, slightly
less faithful, no transcript risk. `audiobook.py` requires both, the raw CLI does not.

### Preset voice + style (CustomVoice)

Speakers: `Vivian`, `Serena`, `Uncle_Fu`, `Dylan`, `Eric` (Chinese natives), `Ryan`, `Aiden`
(English natives), `Ono_Anna` (JP), `Sohee` (KR). No French native preset: expect a light
accent on French. For native French, clone a French reference instead.

```bash
python audiobook.py book.md \
  --model models/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit \
  --voice Ryan --instruct "Voix posee, debit lent, ton neutre." \
  --lang french -o out/book.wav
```

### Design a voice (VoiceDesign)

Describe timbre, age, gender, pace, emotion in the target language.

```bash
python audiobook.py book.md \
  --model models/Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit \
  --instruct "Voix feminine francaise de 40 ans, chaleureuse, debit lent, timbre grave." \
  --lang french -o out/book.wav
```

Then reuse it as a clone reference for consistency across books.

### Options

- `--say-numbers` rewrites emails, phone numbers, postal codes, decimals and integers into
  spoken French before synthesis. See the pronunciation section below.
- `--temperature` default 0.9. Never pass 0: the model loops and emits minutes of audio.
- `--max-tokens` defaults to a per-chunk cap (2.2x chunk length), which stops runaway loops.
- `--chunk-chars 320` target chunk size, `--hard-max 600` hard cap
- `--pause 0.45` inter-chunk pause, `--paragraph-pause 0.9` at paragraph breaks
- `--work-dir` chunk cache (default `<output>.parts`), resume is automatic
- `--overwrite` regenerate chunks, `--dry-run` print the plan
- `--temperature`, `--max-tokens` sampling overrides

Per-chunk wavs are kept in `<output>.parts/`: delete one file to regenerate only that chunk.

### OpenAI-compatible API

```bash
mlx_audio.server --host 127.0.0.1 --port 8000 &
curl -X POST http://127.0.0.1:8000/v1/audio/speech \
  -H "Content-Type: application/json" \
  -d '{"model":"models/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit","input":"Bonjour.","voice":"Ryan","lang_code":"french","response_format":"wav"}' \
  --output out/api.wav
```

Also accepts `instruct`, `ref_audio`, `ref_text`. No streaming in that endpoint.

## Numbers, phones, emails, English words

Probed with the Marius clone, bf16, isolated sentences, transcribed with parakeet (literal) and
whisper (normalizing). Audio: `out/variants_prononciation/`.

| Input | What the model says | Verdict |
|---|---|---|
| `06 12 34 56 78` | zéro six douze trente-quatre cinquante-six soixante-dix-huit | correct |
| `06.12.34.56.78` | same | correct |
| `0612345678` | zéro six mille douze quatre-cinq six | broken |
| `+33 6 12 34 56 78` | plus trente-trois douze trente-quatre... (eats a digit) | risky |
| `1 3 0 0 7` | un trois zéro zéro sept | correct |
| `13007` | mille trois sept | broken (postal code) |
| `zoe.martin@example.com` | zoe.martin at com (drops after @) | broken |
| `zoe point martin arobase example point com` | reads the words, ASR collapses them back | usable, verify by ear |
| `meeting`, `deadline`, `benchmark`, `open source`, `feedback`, `pipeline`, `newsletter` | English pronunciation, no spelling | correct |
| `12 rue des Lilas` | douze rue des Lilas | correct |

`--say-numbers` applies the safe rewrites: spaced phone pairs, digit-by-digit postal codes,
`+33` to "plus trente-trois", `1er` to "premier", decimals to "virgule", emails to
"point / arobase". Check the result with `--dry-run` first: it changes the text, not just the audio.

Emails remain the weak spot: the model reads the spelled form, but no ASR here confirms the
"arobase" lands cleanly. Prefer reading an address in prose over an email when it matters.

## Evaluation

Golden dataset for spoken forms and emails lives in `evals/emails.jsonl`. Text checks run without a model:

```bash
bin/eval
```

Audio and ASR checks require the local model and reference wav:

```bash
bin/eval --audio --limit 2 --threshold 0.6
```

The check writes wavs and an optional JSON report to `out/eval/`. Current audio baseline on emails is low; the dataset tracks the known weak spot.

## Known limits

- Diacritics matter. The model reads the literal spelling: an ASCII file ("mouille", "charge",
  "brule") is pronounced that way. `audiobook.py` warns when French text has zero diacritics.
- Not a realtime voice agent. ~2x faster than realtime on batch; first-token latency is seconds.
- `speed` is not implemented by mlx-audio for this model; adjust `--pause` only.
- Long text is chunked, so prosody does not span chunk boundaries. Keep chunks sentence-aligned.
- Cloning requires consent and rights on the reference audio.

## Alternatives not installed

- `llama.cpp` `llama-tts` (brew `llama.cpp` 0.9.0, GGUF Q4/Q8): one binary, Metal, `--tts-lang fr`,
  cloning via `--tts-speaker-file`, no preset voices, no VoiceDesign, no server.
- Official `qwen-tts` package on PyTorch MPS: reference implementation, needs float32 for cloning,
  ~10 GB RAM, much slower. Only useful for parity checks.
