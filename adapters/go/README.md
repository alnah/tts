# Go adapter

Copy the scripts into `bin/`:

```sh
cp adapters/go/bin/* bin/
```

## Tools

| Tool | Use |
| --- | --- |
| gofmt | Formatting |
| golangci-lint | Lint and static analysis |
| go vet | Static checks |
| go test | Tests |
| go build | Build |

Install `golangci-lint` separately. Commit `go.mod` and `go.sum`.

## Notes

- `gofmt -w .` formats every Go file in the module.
- Add build tags and module paths when the repository holds more than one module.
- Keep `go test ./...` fast. Move slow integration tests behind a build tag or a separate command.
