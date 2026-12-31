# Local text to speech on Apple Silicon

This repository runs local text to speech and voice cloning in French, English, Spanish, and Brazilian Portuguese with Qwen3-TTS 1.7B on MLX (`mlx-audio 0.6.5`). One operator uses it on an Apple M5 with 32 GB of memory. The workflow turns Markdown or text files into wav files, uses no CUDA, and calls no cloud service.

Read [AGENTS.md](AGENTS.md) before you edit. Read [docs/README.md](docs/README.md) for the documentation map.

## What this repository does

The project targets batch audiobook generation. It supports three modes: preset voice plus style, voice design from a text description, and voice cloning from reference audio plus transcript. Long text needs chunking, resume, pauses, and guards against model loops.

| Path | Purpose |
| --- | --- |
| `tts/` | Package: CLI (`cli.py`), text rules (`text.py`), synthesis and cache (`synthesis.py`) |
| `scripts/` | Stable commands: `scripts/check.py`, `scripts/format.py`, `scripts/lint.py`, `scripts/typecheck.py`, `scripts/test.py`, `scripts/build.py`, `scripts/tdd_gate.py` |
| `docs/spec.md` | Project goals, requirements, and acceptance criteria |
| `docs/adr/` | Decision records |
| `docs/design/` | Design documents |
| `docs/architecture/` | Diagrams |
| `docs/quality/` | Coding, testing, review, security, and improvement rules |
| `docs/operations/runbook.md` | Generation, resume, repair, and rollback |
| `tests/` | Unit tests for text helpers and chunk planning |
| `samples/`, `ref/` | Test inputs, reference transcripts, and metadata |
| `models/`, `out/`, `.venv/` | Local only, ignored by Git |

### Installed files and models

| Path | Content |
| --- | --- |
| `.venv` | Python 3.13 + `mlx-audio`, `soundfile`, `fastapi`, `uvicorn` |
| `models/Qwen3-TTS-12Hz-1.7B-Base-8bit` | Voice cloning, fast (default) |
| `models/Qwen3-TTS-12Hz-1.7B-Base-bf16` | Voice cloning, maximum fidelity |
| `models/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit` | 9 preset speakers + emotion/style instruction |
| `models/Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit` | Voice created from a text description |
| `ref/*.wav` | Local reference audio, ignored by Git |
| `ref/*.txt` | Reference transcripts and metadata |
| `samples/` | Test text |
| `out/` | Generated wav files |

The model weights use Apache-2.0. Output is 24 kHz mono. Each 8-bit model uses about 2.9 GB, and the bf16 model uses 4.2 GB.

Cloud TTS costs money per character. It sends the manuscript to a third party. It also gives little control over pronunciation and voice identity.

Local models exist. Long-form generation still needs chunking, resumable caching, pause management, and guards against degenerate loops. Synthesis must run on the local Apple Silicon GPU through MLX. The machine has no CUDA.

The workflow also needs a clear text layer. Diacritics change meaning in French, Spanish, and Portuguese. Numbers, phone numbers, postal codes, emails, and decimals need spoken forms when the output must be read aloud.

## Install and use

### Quick start

```bash
cd ~/workspace/tts && uv sync --group dev --extra tts && source .venv/scripts/activate
```

`--extra tts` installs `mlx-audio`, which runs only on Apple Silicon. `scripts/check.py` runs every gate.

### Languages

Supported codes:

| Language | `--lang` | Aliases |
| --- | --- | --- |
| French | `french` | `fr`, `fr-FR` |
| English | `english` | `en`, `en-US`, `en-GB` |
| Spanish | `spanish` | `es`, `es-ES`, `es-MX` |
| Brazilian Portuguese | `portuguese` | `pt`, `pt-br`, `pt_BR` |

Qwen3 uses `portuguese` as the model code. Put "Brazilian Portuguese" in `--instruct` or clone a Brazilian reference to set the accent. The default `--lang auto` lets the model detect the language. `--say-numbers` requires an explicit language and spells numbers, ordinals, decimals, emails, phone numbers, and postal codes in that language.

### Clone a voice with Base

Use 3 to 10 s of clean audio with one speaker. `--ref-text` must contain the exact transcript. Reference wav files are local assets ignored by Git. Their transcripts and metadata live in `ref/*.txt`.

| Local reference | Content | How to obtain |
| --- | --- | --- |
| `ref/marius_ref.wav` | Marius, French meridional male, professional, 11.6 s, loudness normalized | Copy or cut from the original `reference.mp3`; see `ref/marius_ref.meta.txt` |
| `ref/voice_fr_design.wav` | Royalty-free French female narrator | Generate with VoiceDesign from `ref/voice_fr_design.txt` |

Regenerate the designed narrator:

```bash
python -m tts ref/voice_fr_design.txt \
  --model models/Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit \
  --instruct "Voix feminine francaise posee, debit lent, pour un livre audio." \
  --lang french -o ref/voice_fr_design.wav --overwrite
```

Clone a reference voice:

```bash
python -m tts book.md \
  --model models/Qwen3-TTS-12Hz-1.7B-Base-bf16 \
  --ref-audio ref/marius_ref.wav \
  --ref-text "$(cat ref/marius_ref.txt)" \
  --lang french -o out/book.wav
```

If you omit `--ref-text`, the tool falls back to speaker-embedding-only cloning (x-vector). This still works and is slightly less faithful. It also avoids transcript risk. The CLI requires both options. The raw CLI does not.

### Use a preset voice with CustomVoice

Speakers: `Vivian`, `Serena`, `Uncle_Fu`, `Dylan`, `Eric` (Chinese natives), `Ryan`, `Aiden` (English natives), `Ono_Anna` (JP), `Sohee` (KR). There is no French native preset. Expect a light accent on French. For native French, clone a French reference instead.

```bash
python -m tts book.md \
  --model models/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit \
  --voice Ryan --instruct "Voix posee, debit lent, ton neutre." \
  --lang french -o out/book.wav
```

### Design a voice with VoiceDesign

Describe timbre, age, gender, pace, and emotion in the target language.

```bash
python -m tts book.md \
  --model models/Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit \
  --instruct "Voix feminine francaise de 40 ans, chaleureuse, debit lent, timbre grave." \
  --lang french -o out/book.wav
```

Then reuse the voice as a clone reference for consistency across books.

### Options

- `--say-numbers` rewrites emails, phone numbers, postal codes, decimals, ordinals, and integers in the selected language before synthesis. It requires an explicit `--lang`. See the pronunciation section below.
- `--temperature` defaults to 0.9. Never pass 0: the model loops and emits minutes of audio.
- `--max-tokens` defaults to a per-chunk cap (2.2x chunk length). This stops runaway loops.
- `--chunk-chars 320` sets the target chunk size. `--hard-max 600` sets the hard cap.
- `--pause 0.45` sets the pause between chunks. `--paragraph-pause 0.9` sets the pause at paragraph breaks.
- `--work-dir` sets the chunk cache directory (default `<output>.parts`). Resume is automatic.
- `--overwrite` regenerates chunks. `--dry-run` prints the plan.
- `--temperature` and `--max-tokens` override sampling.

The tool keeps per-chunk wav files in `<output>.parts/`. Delete one file to regenerate only that chunk.

### Call the OpenAI-compatible API

```bash
mlx_audio.server --host 127.0.0.1 --port 8000 &
curl -X POST http://127.0.0.1:8000/v1/audio/speech \
  -H "Content-Type: application/json" \
  -d '{"model":"models/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit","input":"Bonjour.","voice":"Ryan","lang_code":"french","response_format":"wav"}' \
  --output out/api.wav
```

The endpoint also accepts `instruct`, `ref_audio`, and `ref_text`. It does not stream.

## Performance on an M5 with 32 GB

Test: 1.7B model, French text with real accents, 6 chunks, 808 characters.

| Mode | Audio | Compute | RTF | Peak RAM |
| --- | --- | --- | --- | --- |
| CustomVoice `Ryan` 8-bit | 61.0 s | 25.6 s | 2.38x | 5.6 GB |
| VoiceDesign 8-bit | 67.7 s | 28.5 s | 2.37x | 5.6 GB |
| Base clone 8-bit | 54.5 s | 25.6 s | 2.13x | 5.6 GB |
| Base clone bf16 | 54.8 s | 42.3 s | 1.29x | 7.4 GB |
| Marius clone 8-bit | 48.2 s | 22.2 s | 2.01x | 5.6 GB |
| Marius clone bf16 | 50.1 s | 34.7 s | 1.34x | 7.4 GB |

RTF means audio seconds per compute second. A higher value is better. One hour of audiobook takes about 25 minutes of compute at 8-bit and about 47 minutes at bf16. Model load takes about 1.5 s when warm and 20 s when cold. Whisper-large-v3-turbo retranscription of all outputs gives clean French with no dropped words.

8-bit is 1.5 to 1.7 times faster than bf16. Nobody has verified the difference by ear yet. ASR is clean on both, including accents and consonants. Keep bf16 when fidelity matters. Use 8-bit for bulk generation.

## Numbers, phones, emails, and English words

Tests used the Marius clone, bf16, isolated sentences, and transcription with parakeet (literal) and whisper (normalizing). Audio files are in `out/variants_prononciation/`.

| Input | What the model says | Verdict |
| --- | --- | --- |
| `06 12 34 56 78` | zero six douze trente-quatre cinquante-six soixante-dix-huit | correct |
| `06.12.34.56.78` | same | correct |
| `0612345678` | zero six mille douze quatre-cinq six | broken |
| `+33 6 12 34 56 78` | plus trente-trois douze trente-quatre... (eats a digit) | risky |
| `1 3 0 0 7` | un trois zero zero sept | correct |
| `13007` | mille trois sept | broken (postal code) |
| `zoe.martin@example.com` | zoe.martin at com (drops after @) | broken |
| `zoe point martin arobase example point com` | reads the words; ASR collapses them back | usable; verify by ear |
| `meeting`, `deadline`, `benchmark`, `open source`, `feedback`, `pipeline`, `newsletter` | English pronunciation, no spelling | correct |
| `12 rue des Lilas` | douze rue des Lilas | correct |

`--say-numbers` applies the safe rewrites for the selected language: phone digits or pairs, digit-by-digit postal codes, ordinals, decimals, and emails with local words for dot, at-sign, low line, and dash. For French it also maps `+33` to "plus trente-trois" and `1er` to "premier". Run `--dry-run` first to check the result. The option changes the text, not just the audio.

Emails remain the weak spot. The model reads the spelled form, but no ASR here confirms that "arobase" lands cleanly. When an address matters, read it in prose instead of reading an email.

## Golden evaluation

The golden dataset for spoken forms and emails lives in `evals/emails.jsonl`. Text checks run without a model:

```bash
scripts/eval_emails.py
```

Audio and ASR checks require the local model and reference wav:

```bash
scripts/eval_emails.py --audio --limit 2 --threshold 0.6
```

The check writes wav files and an optional JSON report to `out/eval/`. The current audio baseline on emails is low. The dataset tracks this known weak spot.

## Known limits

- Diacritics matter. The model reads the literal spelling. An ASCII file ("mouille", "charge", "brule") is pronounced that way. `python -m tts` warns when French, Spanish, or Portuguese text has zero diacritics.
- This is not a realtime voice agent. Batch speed is about 2x faster than realtime, and first-token latency is seconds.
- `mlx-audio` does not implement `speed` for this model. Adjust `--pause` only.
- Long text is chunked, so prosody does not span chunk boundaries. Keep chunks sentence-aligned.
- Cloning requires consent and rights for the reference audio.

## Alternatives not installed

- `llama.cpp` `llama-tts` (brew `llama.cpp` 0.9.0, GGUF Q4/Q8): one binary, Metal, `--tts-lang fr`, cloning via `--tts-speaker-file`. It has no preset voices, no VoiceDesign, and no server.
- Official `qwen-tts` package on PyTorch MPS: reference implementation. It needs float32 for cloning, about 10 GB of RAM, and much more time. Use it only for parity checks.
