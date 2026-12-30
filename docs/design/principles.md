# Design rules

These rules apply to the Python code in this repository. Use them when you design modules, boundaries, and data.

## Situation

Good boundaries make the TTS pipeline easier to test and change. The rules below cover data, input parsing, side effects, and module design.

## Problem

Bare strings and numbers hide meaning. Untrusted input spreads invalid data through the core. Global state and hidden model calls make tests slow and fragile. Large modules mix decisions that change at different speeds.

## Response

### Data and types

- Model the domain with named types or enums. Use `ModelPrecision`, `SampleRate`, or `Chunk`, not a bare string or integer for concepts that can be confused.
- Use enums for states and modes. Make invalid states hard to construct.
- Return a new value instead of changing an input.
- Give units to sensitive values: duration, sample rate, memory, and pause length.

### Parse at the boundary

Validate untrusted input at the edge of the system. Convert raw data into a type that guarantees the invariant. Examples of edges:

- CLI arguments
- input files from disk
- reference metadata and transcripts
- environment variables
- model and evaluation configuration

Use `argparse`, dataclasses, or a small parser at the boundary. After the boundary, the core receives valid values. Avoid repeated defensive checks inside the core.

### Separate behaviour from data

- Prefer pure functions for text rules. A pure function depends on its arguments and returns a result without hidden state.
- Keep side effects at the edges: model load, disk access, clock, randomness, logs, and audio output.
- Pass dependencies as arguments: generator, sample rate, output path, or configuration. Avoid global variables and singletons.

### Modules and boundaries

- Keep text preprocessing, chunk planning, synthesis, and concatenation separate.
- Keep the interface small and the implementation free to change.
- Prefer composition over inheritance.
- Make module boundaries clear in imports, folders, and tests.
- Test each module through its public interface. Keep MLX imports lazy so pure tests run without a model.

## Evaluation

### Readability and intent

Make code readable for humans and compact enough for an agent context window. Use names that state the workflow meaning. Use types that make the valid shape visible. Put the reason in a comment only when the code does not show it.
