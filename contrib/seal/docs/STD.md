# SEAL 2.0 standard surface

Thin modules (declarations + conventions). Many ops are **builtins** implemented by the runtime.

| Module | Role |
|--------|------|
| `std/fs` | path/file helpers, try_* I/O |
| `std/io` | print-oriented helpers |
| `std/net` | TCP (`tcp_*`) |
| `std/os` | env, time, process, path_exists |
| `std/mem` | buffers / ownership notes |
| `std/ffi` | extern/export patterns |

Prefer Result-style `try_*` APIs; see `docs/ERRORS.md`.
