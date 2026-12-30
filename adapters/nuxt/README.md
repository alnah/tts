# Nuxt adapter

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
    "typecheck": "nuxi typecheck",
    "test": "vitest run",
    "build": "nuxi build"
  }
}
```

Keep server and client code in separate modules. Move route-level integration tests to a medium test gate.
