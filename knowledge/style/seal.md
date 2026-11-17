# SEAL style and idioms

- Compiler is `python3 sealc.py` (version 3.5.0 in contrib). `sealc.py test` is the harness; `sealc.py compile file.seal -o out`.
- Use the existing stdlib (`std/`) and diagnostic style. Do not weaken tests.
- New tools (formatter, linter, LSP, package system) should be written in SEAL where practical, bootstrapped in Python only if needed.
- Paper/testnet only; no host secrets.
