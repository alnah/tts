# Language adapters

The core repository is language-agnostic. A language adapter connects one stack to the stable command interface in `bin/`.

## What an adapter provides

1. Executable scripts in `bin/` for `format`, `lint`, `typecheck`, `test`, and `build`.
2. A dependency manifest and a pinned tool version.
3. A short guide that lists prerequisites, commands, and known limits.
4. A build that produces the same result from the same inputs.

## Rules

- Do not add a language name, package manager, or tool name to the core guides.
- Do not move adapter logic into `bin/check` or CI.
- Keep adapter files in this directory or in a separate branch. Use a symlink or a copy step to expose the scripts in `bin/`.
- Keep the gate order and exit-code contract from [bin/README.md](../bin/README.md).
- Add a test that shows `bin/check` fails when a gate is missing.

## Steps

1. Read [bin/README.md](../bin/README.md).
2. Install the language toolchain.
3. Implement the five gate scripts.
4. Run `bin/check` on a fresh clone after dependency installation.
5. Document the adapter in a `README.md` under `adapters/<language>/`.
6. Open a pull request with the command output.

## Template maintenance adapter

The template itself uses a maintenance adapter in `bin/` to check its Markdown, links, scripts, and layout. Replace it with a language adapter when you start an application.

## Included language adapters

- [Go](go/README.md)
- [Python](python/README.md)
- [JavaScript and TypeScript](js-ts/README.md)
- [Vue](vue/README.md)
- [Nuxt](nuxt/README.md)
- [Astro](astro/README.md)

Copy the adapter scripts into `bin/` and install its tools. Choose one adapter per project. A monorepo can use a small root adapter that runs `bin/check` in each package.

## Optional processes

A process adapter can add a specification workflow or a release workflow. The Spec Kit adapter is one example: [adapters/spec-kit/README.md](spec-kit/README.md).
