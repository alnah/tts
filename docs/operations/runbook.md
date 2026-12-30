# Runbook

Local batch TTS tool. There is no service to deploy. This runbook covers generation, cache recovery, and cleanup.

## Situation

Run the tool on macOS with Apple Silicon. Install dependencies: `uv sync --group dev --extra tts`. Confirm local models exist under `models/`, or pass a Hugging Face id with `--model`. Run `scripts/check.py` before a batch.

## Problem

A long batch can stop after minutes of work. A bad chunk can loop, produce wrong audio, or block resume. A failed regeneration can also replace a good output file. The steps below show how to generate, resume, repair, and roll back safely.

## Response

### Generate

1. Check the chunk plan first: `python audiobook.py samples/sample_fr.md --model models/Qwen3-TTS-12Hz-1.7B-Base-8bit --dry-run`.
2. Run the real command with the chosen model, reference, and output path.
3. Watch per-chunk lines for RTF and runaway warnings.
4. Confirm the output duration and listen to a sample.

### Resume and repair

1. Chunk wavs live in `<output>.parts/`, named `0001.wav` and onward.
2. After an interrupted run, rerun the same command. The tool reuses cached chunks.
3. For one bad chunk, delete only its wav and rerun.
4. For full regeneration, pass `--overwrite` or delete `<output>.parts/`.
5. For rollback, keep the previous output wav until the new one is verified. Move it back on failure.

### Incident

1. Stop the run on repeated runaway warnings.
2. Check the offending chunk text and the model precision.
3. Confirm temperature is not zero.
4. Delete the bad chunk cache and regenerate.
5. Record the chunk text and model in a bug issue when it repeats.

### Cleanup

- `out/` is generated and ignored by Git.
- `dist/` and caches are ignored by Git.
- `.tdd/` evidence is local and never committed.
- Models and reference wavs stay outside Git.

### Containers and secrets

No container is needed for local batch runs. Install tools in the virtual environment and keep secrets out of the repository. `.env.example` lists variable names only.

## Evaluation

### Monitor and cost signals

- Wall compute time and average RTF per run.
- Peak memory via Activity Monitor or `/usr/scripts/time -l`.
- Audio seconds per compute second: expect near 2x for 8-bit and near 1.3x for bf16.
- Runaway chunk warning count.

### Postmortem triggers

Data loss of cached chunks, wrong output published, or a repeated loop failure. Record facts, decisions, and fixes.
