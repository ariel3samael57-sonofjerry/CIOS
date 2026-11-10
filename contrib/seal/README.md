# SEAL 3.5.0 — Phase H tip

Maturity release consolidating post-3.0 work:

- Richer stdlib (JSON has/find, FNV hash)
- Diagnostic hints
- `map_clear`
- OS: `dir_create`, `file_remove`, `env_set`

```sh
python3 sealc.py version   # SEAL compiler 3.5.0
python3 sealc.py test
python3 sealc.py compile examples/os34.seal -o os --release
```

Prefer this over 3.0 for new work.
