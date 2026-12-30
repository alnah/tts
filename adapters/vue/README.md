# Vue adapter

Use the JavaScript and TypeScript adapter scripts:

```sh
cp adapters/js-ts/bin/* bin/
```

Set these scripts in `package.json`:

```json
{
  "scripts": {
    "format": "prettier --write .",
    "lint": "eslint .",
    "typecheck": "vue-tsc --noEmit",
    "test": "vitest run",
    "build": "vite build"
  }
}
```

Use `vue-tsc` for type checks. `tsc` alone does not check Vue templates. Keep component tests close to the component and move slow browser tests to a separate gate.
