# Astro adapter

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
    "typecheck": "astro check",
    "test": "vitest run",
    "build": "astro build"
  }
}
```

`astro check` validates components, content collections, and TypeScript. Keep content schema changes in the same pull request as the content that uses them.
