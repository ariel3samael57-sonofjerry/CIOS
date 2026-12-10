## SEAL Package Manager Interface Contract

Job #2193 defines the core interface contract, verified against contrib/seal/sealc.py and superseding the #2118 draft. All operations remain paper/testnet only.

## Future/LSP Section

PR #2084 adds LSP integration for package enumeration, simulated installation, dependency checks, and LSP handler registration. This section is marked future and consistent with sealc.py reality; no network or live execution is implied. CI checks must pass before merge.
# SEAL Package Manager — Interface Contract

<!-- job #2193 (LANG). Replaces the earlier #2118 draft, which described entry
points and status codes that do not exist in the tree. Everything below is
checked against contrib/seal/sealc.py on main. Paper/testnet only: the package
manager never touches the network, wallets, keys or secrets. -->

This is the contract that `sealc pkg` keeps today, and the rules any later
change has to follow. If the code and this page disagree, the code is a bug or
this page is stale; fix one of them in the same PR.

## 1. Scope

- **Local path dependencies only.** There is no registry, no download, no
  `seal verify` / `seal import`. (The offline media workflow in
  `contrib/seal/docs/package-manager.md` is a *proposal*, not implemented.)
- One package = one directory with a `Seal.toml` at its root.
- Deterministic: the same tree always produces the same `Seal.lock`.

## 2. Manifest (`Seal.toml`) — current flat layout

Read by `sealc.parse_seal_toml()` (a line-based `key = value` reader, not a
full TOML parser).

| Key       | Type            | Default              | Meaning                                  |
|-----------|-----------------|----------------------|------------------------------------------|
| `name`    | string          | directory name       | package name                             |
| `version` | string          | `"0.0.0"`            | package version (should be semver)       |
| `entry`   | string          | `"main.seal"`        | entry source, relative to package root   |
| `sources` | list of strings | `[]`                 | extra sources compiled with the entry    |
| `deps`    | list of strings | `[]`                 | path dependencies, relative to root      |
| `output`  | string          | none                 | output binary path                       |

Reader limits that callers must respect:

- Lists must be written on **one line** (`deps = ["../a", "../b"]`).
- Unknown keys are ignored silently; `#` comments are allowed on their own line.
- Values must not contain `,`, `[` or `]` inside list items.

Example (`contrib/seal/examples/pkg_app/Seal.toml`):

```toml
name = "pkgapp"
version = "1.0.0"
entry = "src/main.seal"
sources = []
deps = ["../pkg_lib"]
output = "target/pkgapp"
```

## 3. Commands

All commands take `-C/--directory DIR` (default `.`). Exit code `0` on success,
`1` on usage error; a missing `Seal.toml` raises `SealError` (non-zero exit,
message `no Seal.toml in <dir>`).

| Command                        | Reads        | Writes          | Output on success                 |
|--------------------------------|--------------|-----------------|-----------------------------------|
| `sealc pkg init [--name N]`    | —            | `Seal.toml`, `src/main.seal` | `OK: package initialized in <dir>` |
| `sealc pkg add PATH`           | `Seal.toml`  | `Seal.toml` (`deps` line) | `OK: added dep PATH`        |
| `sealc pkg lock`               | `Seal.toml`  | `Seal.lock`     | `OK: wrote <dir>/Seal.lock`       |
| `sealc pkg status`             | `Seal.toml`, `Seal.lock` | — | `name version`, `deps: [...]`, `lock: ...` |

Guarantees:

- `init` never overwrites an existing `Seal.toml` (writes `version = "0.1.0"`).
- `add` is idempotent: adding a path already in `deps` leaves the list as is.
- `add` rewrites only the `deps` line (or appends one); other lines are kept.
- No command follows a dependency outside what `deps` names.

## 4. Lockfile (`Seal.lock`)

JSON, two-space indent, trailing newline:

```json
{
  "name": "pkgapp",
  "version": "1.0.0",
  "deps": ["../pkg_lib"]
}
```

Today the lock records the direct path list only. It does **not** pin content
hashes or transitive deps; consumers must not assume it does.

## 5. Build-time resolution

`sealc project build` / `load_project()` walks `deps` in order:

1. Directory with `Seal.toml` → load that package recursively, merge programs.
2. Directory without `Seal.toml` → merge every `*.seal` under it (sorted).
3. Single `.seal` file → merge it.
4. Anything else → error.

`merge_programs()` just concatenates structs, enums, modules, functions,
externs and `use` lists in manifest order; it does not detect duplicate names.
New code should treat a duplicate top-level name across packages as an error
rather than rely on whatever the later stages do with it.

## 6. Structured manifest (next step, job #2037)

Job #2037 adds `contrib/seal/seal/package_manifest.py`, a strict reader for a
sectioned layout, parsed with `tomllib`:

```toml
[package]
name = "pkgapp"
version = "1.0.0"
entry = "src/main.seal"

[dependencies]
pkg_lib = { path = "../pkg_lib" }
mathlib = ">=0.2, <1.0"
```

Contract of that module:

- `parse(text)` / `load(path)` → dict, or `ManifestError` with a clear reason
  (bad TOML, missing/invalid name or semver version, unknown `[package]` key,
  bad dependency spec, remote `path` such as `https://`).
- `from_legacy(text)` converts the flat layout of section 2 and validates it,
  so every existing example keeps working.
- `dependencies(manifest, root)` resolves `path` deps to absolute paths.
- `satisfies(version, constraint)` supports `>= <= > < = ^ ~`, comma = AND.

`sealc pkg` is not switched over yet. When it is, the flat layout must keep
loading through `from_legacy()` for at least one release.

## 7. Rules for future changes

1. Offline only. A remote URL in any dependency field is an error, never a
   fetch.
2. Never execute code from a dependency while resolving or locking.
3. Changing `Seal.lock` shape needs a `"lock_version"` field and a reader that
   still accepts the current shape.
4. Every behaviour in sections 3–5 needs a test in `contrib/seal/tests/`
   before it changes.
5. Paper/testnet only; no keys, wallets or secrets in manifests or locks.

## Sources

- `contrib/seal/sealc.py`: `parse_seal_toml`, `load_project`, `pkg` subcommands.
- `contrib/seal/examples/pkg_app`, `pkg_lib`, `pkg_priv`, `project`.
- Job #2037 branch `ec2/q-2037-add-package-manager-skeleton-for-seal-ho`.
