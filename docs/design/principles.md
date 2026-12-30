# Design rules

These rules apply to every language. Use them when you design modules, boundaries, and data.

## Situation

Good boundaries make code easier to test and change. The rules below cover data, input parsing, side effects, and module design. Apply them as early as the design phase.

## Problem

Bare strings and numbers hide meaning. Untrusted input spreads invalid data through the core. Global state and hidden side effects make tests slow and fragile. Large modules mix decisions that change at different speeds.

## Response

### Data and types

- Model the domain with named types. Do not pass bare strings or numbers for concepts that can be confused. For example, use a `UserId` type, not `string`, and use `Cents` or `Money`, not a bare integer.
- Use tagged unions or enums for states and variants. Make invalid states hard to construct.
- Make values immutable by default. Return a new value instead of changing an input.
- Give units to sensitive values: duration, money, size, and time zone.

### Parse at the boundary

Validate untrusted input at the edge of the system. Convert raw data into a type that guarantees the invariant. Examples of edges:

- HTTP requests and responses
- CLI arguments
- files and environment variables
- database rows
- third-party APIs
- LLM outputs

Use a schema or a parser such as JSON Schema, OpenAPI, Zod, Pydantic, or typed decoders. After the boundary, the core receives only valid types. Avoid repeated defensive checks inside the core.

### Separate behaviour from data

- Prefer pure functions for business rules. A pure function depends on its arguments and returns a result without hidden state.
- Keep side effects at the edges: network, disk, clock, randomness, logs, and metrics.
- Pass dependencies as arguments: HTTP client, database, clock, logger, and configuration. Avoid global variables and singletons.

### Modules and boundaries

- A module hides a decision that is likely to change. Examples: an external API, an LLM provider, a database, a parser, or an extractor.
- Keep the interface small and the implementation free to change.
- Prefer composition over inheritance.
- Make module boundaries clear in imports, folders, and tests.
- Test each module through its public interface.

## Evaluation

### Readability and intent

Make code readable for humans and compact enough for an agent context window. Use names that state the business meaning. Use types that make the valid shape visible. Put the reason in a comment only when the code does not show it.
