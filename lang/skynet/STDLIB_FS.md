# Skynet `fs` stdlib (v0.1.1)

This module is part of Skynet v0.1.1. It lets Skynet programs inventory files
and write reports under a locked write root. Import it with:

```sky
import "fs";
```

`import "fs"` is a reserved stdlib name (not a file path). The module is
built in the interpreter.

## Write root

Writes are allowed only under `SKYNET_FS_WRITE_ROOT`, which defaults to
`~/cios/out`. The path is resolved; `../` traversal outside that root is
rejected with `Err`.

The CIOS EC2 launcher `~/cios/bin/skynet` sets the write root to
`/home/ec2-user/cios/out`.

## Functions

All I/O helpers return a `Result` (`Ok` or `Err`). Wrong argument types are
language faults, like the other builtins.

| Call | Result |
| --- | --- |
| `fs.write_root()` | `Ok` of the allowed write directory |
| `fs.exists(path)` | `Ok` bool |
| `fs.is_file(path)` / `fs.is_dir(path)` | `Ok` bool |
| `fs.size(path)` | `Ok` int, or `Err` if not a file |
| `fs.list_dir(path)` | `Ok` list of names (secret names omitted) |
| `fs.walk_files(path)` | `Ok` list of file paths; skips `.venv`, `.git`, `__pycache__`, `node_modules`, and secret names; does not follow symlinks |
| `fs.read_text(path)` | `Ok` UTF-8 text, or `Err` (missing, not UTF-8, or larger than 2 MiB) |
| `fs.write_text(path, content)` | `Ok(())` only if `path` resolves under the write root |
| `fs.join(...)`, `fs.basename(path)`, `fs.dirname(path)` | path string helpers |

## Safety

These paths are refused for both read and write:

- Names: `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa`,
  `id_ed25519`, `authorized_keys`, and names containing `secret`,
  `credential`, `apikey`, or `api_key`
- Directories: `~/.ssh` and the live trading bot trees
  (`kraken-ai-spot-bot-full-integration-1.0.0`,
  `kraken-ai-spot-bot-1.1.0-production`, `kraken_v12_reconstructed`,
  `ibkr-forex-ai-production`)

Extra deny prefixes can be added with `SKYNET_FS_DENY_PREFIXES` (colon-separated).

Reads of ordinary files elsewhere are allowed so inventory programs can walk
trees such as `~/cios/languages`. Do not point `fs` at credentials.
