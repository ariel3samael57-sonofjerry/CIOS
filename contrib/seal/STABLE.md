# SEAL 3.5 Stable

This is the production freeze for the 3.5 line (Phase H tip).

- Core language (see `docs/SPEC.md`) is stable.
- Dual interpreter + C backend. The native backend fails loudly
  (a clear `SealError`, never silent wrong code) on constructs it
  cannot compile correctly — see `docs/FEATURE_MATRIX.md`.
- Packages, path deps, `pub` privacy.
- Native: strings, collections, TCP, HTTP GET, process/env/time, args.
- Editor: VS Code extension + LSP diagnostics.
- Docs site and tutorials included.

Prefer SEAL 3.5.0 for new work. The 3.0 and 2.0 lines are superseded;
see `HISTORY.md` for the lineage and `CHANGELOG.md` for release notes.
