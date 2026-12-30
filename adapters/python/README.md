# Python adapter

Copy the scripts into `bin/`:

```sh
cp adapters/python/bin/* bin/
```

## Tools

| Tool | Use |
| --- | --- |
| ruff | Formatting and lint |
| mypy | Type checking |
| pytest | Tests |
| build | Package build |

Add the tools and the project to `pyproject.toml`. Commit the lock file from your package manager, such as `uv.lock` or `poetry.lock`.

## Notes

- Replace `mypy .` with `pyright` when the project uses Pyright.
- Install the package in editable mode before `bin/check` in a fresh environment.
- Keep `pytest` fast. Mark slow tests and run them in a separate gate when needed.
