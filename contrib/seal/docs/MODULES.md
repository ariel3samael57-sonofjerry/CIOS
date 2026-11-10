# SEAL 1.9 modules

- `pub fn` is visible to other files and packages.
- Private `fn` stays in its defining file (checked via `origin`).
- Dependencies: list local paths in `Seal.toml` under `deps`.
