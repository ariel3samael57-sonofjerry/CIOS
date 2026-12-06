# SEAL package manager: integration points with the CIOS journal

<!-- queue job #2717. Written by Grok direct from the source on main: contrib/seal/sealc.py (pkg/project commands, parse_seal_toml, load_project), contrib/seal/cios_journal.py, kernel/journal.c and docs/contracts/telemetry-log.md. Behaviour marked "checked" was run against a scratch package in /tmp. -->

Today the SEAL package manager and the journal module do not touch: `sealc.py` never imports `cios_journal`. This note records what each side provides, then names the places where package events could be written as journal lines without changing the journal format. Part 5 lists gaps found while reading.

## 1. What the package manager does today

`sealc pkg` has four subcommands. All take `-C DIR` (default `.`).

| Command | Effect | Output on success |
|---|---|---|
| `pkg init [--name N]` | `project_init`: writes `Seal.toml` and `src/main.seal` only if missing | `OK: package initialized in <root>` |
| `pkg add PATH` | appends PATH to `deps` (no duplicate), rewrites the `deps = [...]` line, or adds one | `OK: added dep <PATH>` |
| `pkg lock` | writes `Seal.lock` as JSON `{name, version, deps}`, indent 2 | `OK: wrote <root>/Seal.lock` |
| `pkg status` | prints `name version`, `deps: [...]`, then the lock text or `lock: (none)` | (as printed) |

Every subcommand except `init` fails with `no Seal.toml in <root>` when the manifest is missing.

`Seal.toml` is read by `parse_seal_toml`, a line parser, not TOML: `key = value`, `#` comments, and `sources`/`deps` as bracketed comma lists. Defaults: `name` = directory name, `version` = `0.0.0`, `entry` = `main.seal`, empty `sources` and `deps`, no `output`. `pkg init` writes `entry = "src/main.seal"`, `version = "0.1.0"` and `output = "target/<name>"`. `pkg add` writes Python `repr` quoting (`deps = ['../b']`, checked); the parser strips either quote style.

`load_project` (used by `project check`/`build`) resolves each dep relative to the package root:

- a directory with `Seal.toml`: loaded recursively with `load_project` and merged;
- a directory without one: every `*.seal` under it, sorted, merged;
- a file: loaded and merged;
- anything else: `SealError("dep not found: ...")`.

`Seal.lock` is written and printed, but nothing reads it when building.

## 2. What the journal provides

`contrib/seal/cios_journal.py` mirrors `kernel/journal.c` and `docs/contracts/telemetry-log.md`:

- A stored line is `TAG message\n`, TAG one of `INF`, `WRN`, `ERR`, `DBG`.
- The message is clipped at the first NUL, then to 79 characters (`JRN_LINE` 80 including the NUL).
- The ring holds 64 entries (`JRN_MAX`); `get(0)` is newest; `flush()` writes oldest first.
- `journal_load` (and `parse_records`) reads at most 2047 bytes, takes the level from the first byte when the fourth byte is a space, and drops an empty message.
- No timestamps, pids or sequence numbers. The kernel writes `var/log/cios.log` (fallback `cios.log`) and `journal_flush` replaces the whole blob with the current ring.

## 3. Proposed integration points

The rule for all of them: build the line with `cios_journal.format_line(level, msg)`, so the output is exactly what the kernel loader accepts, and keep each message well under 79 characters. Log dep strings as written in `Seal.toml` (relative), never resolved absolute paths, which would be clipped.

| Hook (in `sealc.py`) | Level | Message |
|---|---|---|
| after `pkg init` succeeds | INF | `seal pkg init <name> <version>` |
| after `pkg add` (new dep) | INF | `seal pkg add <name> dep <path>` |
| `pkg add` with a dep already listed | DBG | `seal pkg add <name> dep <path> (exists)` |
| after `pkg lock` | INF | `seal pkg lock <name> <version> deps=<count>` |
| `load_project` raises `dep not found` | ERR | `seal pkg dep missing <path>` |
| `load_project` raises `source not found` | ERR | `seal pkg source missing <path>` |
| `project build` success | INF | `seal build <name> <version> ok` |
| `pkg status` with no `Seal.lock` | WRN | `seal pkg <name> unlocked` |

How the lines reach a journal:

1. **Host side (first step).** An opt-in `--journal FILE` option on `sealc`. Each hook appends one `format_line` result. No change to default output, so existing tests stay valid. Because the kernel loader only reads the first 2047 bytes, the host writer should keep the file as a flush of a `Journal` ring (load, log, write `flush()`), not grow it without limit. `is_canonical()` can check the result.
2. **Inside CIOS.** When SEAL tooling runs in the OS, call `journal_log` with the same messages, so the host and in-OS lines match byte for byte.
3. **Tests.** Each hook can be tested by running the command against a temp package with `--journal`, then `parse_records` on the file and comparing `(level, message)` tuples.

## 4. Order of work

1. Add the `--journal` option and the INF hooks for `init`, `add` and `lock` (smallest, no behaviour change).
2. Add the ERR hooks in `load_project` failures.
3. Fix gap 5.1 before logging a cycle, so the journal never records a crash instead of a clear error.

## 5. Gaps found

1. **Dependency cycles crash.** `load_project` keeps no visited set across package deps. Two packages that list each other (`pkg add ../b` in `a`, `pkg add ../a` in `b`) make `project check` fail with `sealc: error: maximum call depth exceeded` (checked). It should raise a `SealError` naming the cycle.
2. **The lock file is unused.** `Seal.lock` records `name`, `version` and `deps` only (no hashes, no resolved paths), and no command compares it with `Seal.toml`.
3. **`docs/package-manager.md` describes commands that do not exist.** It documents `seal verify`, `seal import`, `seal install`, a signed `manifest.json` and tarball packages. None of these are in `sealc.py`; the real commands are in part 1 above and in `docs/MODULES.md`.
4. **`tests/test_package_manifest.py` cannot be collected.** It imports `seal.package_manifest` or `seal.manifest`, and there is no `seal` package under `contrib/seal`, so pytest stops with a collection error (checked). It also expects `[package]`/`[dependencies]` tables, which `parse_seal_toml` does not support.
5. **`pkg add` rewrites any line starting with `deps`**, including a key such as `deps_note`, and does not check that the path exists.
