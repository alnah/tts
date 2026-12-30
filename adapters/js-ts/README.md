# JavaScript and TypeScript adapter

Copy the scripts into `bin/`:

```sh
cp adapters/js-ts/bin/* bin/
```

The scripts call `package.json` scripts. Add these scripts to `package.json` and install the tools as development dependencies:

```json
{
  "scripts": {
    "format": "prettier --write .",
    "lint": "eslint .",
    "typecheck": "tsc --noEmit",
    "test": "vitest run",
    "build": "tsc -p tsconfig.build.json"
  }
}
```

## Rules

- Enable `strict: true` in `tsconfig.json`.
- Commit the lock file.
- Use Prettier or Biome for formatting, not both.
- Keep `typecheck` separate from `build`.
- Run `npm run build` only on the server or CI when the project has no build step.

## Variants

Use `biome check` for lint when Biome replaces ESLint. Keep the same script names and exit codes.
