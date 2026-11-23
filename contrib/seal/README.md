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
