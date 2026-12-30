# Runbook

Local batch TTS tool. There is no service to deploy. This runbook covers generation, cache recovery, and cleanup.

## Setup

1. Use macOS on Apple Silicon.
2. Install dependencies: `uv sync --group dev --extra tts`.
3. Confirm local models exist under `models/`, or pass a Hugging Face id with `--model`.
4. Run `bin/check` before a batch.

## Generate

1. Check the chunk plan first: `python audiobook.py samples/sample_fr.md --model models/Qwen3-TTS-12Hz-1.7B-Base-8bit --dry-run`.
2. Run the real command with the chosen model, reference, and output path.
3. Watch per-chunk lines for RTF and runaway warnings.
4. Confirm the output duration and listen to a sample.

## Resume and repair

1. Chunk wavs live in `<output>.parts/`, named `0001.wav` and onward.
2. After an interrupted run, rerun the same command. The tool reuses cached chunks.
3. For one bad chunk, delete only its wav and rerun.
4. For full regeneration, pass `--overwrite` or delete `<output>.parts/`.
5. For rollback, keep the previous output wav until the new one is verified. Move it back on failure.

## Monitor and cost signals

- Wall compute time and average RTF per run.
- Peak memory via Activity Monitor or `/usr/bin/time -l`.
- Audio seconds per compute second: expect near 2x for 8-bit and near 1.3x for bf16.
- Runaway chunk warning count.

## Incident

1. Stop the run on repeated runaway warnings.
2. Check the offending chunk text and the model precision.
3. Confirm temperature is not zero.
4. Delete the bad chunk cache and regenerate.
5. Record the chunk text and model in a bug issue when it repeats.

## Postmortem triggers

Data loss of cached chunks, wrong output published, or a repeated loop failure. Record facts, decisions, and fixes.

## Cleanup

- `out/` is generated and ignored by Git.
- `dist/` and caches are ignored by Git.
- `.tdd/` evidence is local and never committed.
- Models and reference wavs stay outside Git.

## Containers and secrets

No container is needed for local batch runs. Install tools in the virtual environment and keep secrets out of the repository. `.env.example` lists variable names only.
