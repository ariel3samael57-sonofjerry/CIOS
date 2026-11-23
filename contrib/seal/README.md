# SEAL 3.5.0 — Phase H tip

Mature systems language with a dual interpreter + C backend, packages,
FFI, and a growing stdlib. **3.5.0 is the current version — prefer it
for all new work.** See `STABLE.md` for the stability statement and
`HISTORY.md` for the version lineage.

What's in 3.5.0 (consolidating 3.1–3.4):

- Richer stdlib (JSON has/find, FNV hash)
- Diagnostic hints
- `map_clear`
- OS: `dir_create`, `file_remove`, `env_set`

```sh
python3 sealc.py version   # SEAL compiler 3.5.0
python3 sealc.py test
python3 sealc.py compile examples/os34.seal -o os --release
```

Docs:

- `docs/LANGUAGE.md` — language tour
- `docs/SPEC.md` — normative core spec
- `docs/STD.md` — stdlib modules + builtin inventory
- `docs/MODULES.md` — modules, visibility, packages
- `docs/TUTORIALS.md` — walkthroughs (also as HTML in `docs/site/`)
- `docs/FEATURE_MATRIX.md` — interpreter vs native backend
- `docs/ERRORS.md` — Result discipline
- `docs/MEMORY.md` — memory ownership

Examples live in `examples/`; the test suite in `tests/`.

Editor tooling (all Python, all using the real lexer/parser/checker):

- `sealc lsp` — language server over stdio: `publishDiagnostics` from
  the parser/checker on open/change/save (project-aware: `use` imports
  and Seal.toml sources/deps resolve from disk; the open document is
  checked from its buffer text) plus `textDocument/formatting`.
- `sealc fmt` — token-based formatter (see `seal_format.py`): canonical
  spacing + 4-space indent, preserves `//` comments, refuses broken
  code, idempotent. `sealc fmt --check` for CI.
- `seal_linter.py` — AST-based linter: unused lets/params/bindings,
  unused private functions, empty bodies, unreachable code, plus
  trailing-whitespace/tab/long-line style warnings. Exit 1 on errors.
- `editors/vscode-seal/` — VS Code extension (3.5.0): syntax
  highlighting, `sealc check` diagnostics on open/save, and the
  `language-configuration.json` (comments, brackets, indentation).

