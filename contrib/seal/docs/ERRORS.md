# Result discipline (since 1.8)

Prefer **fallibility over abort**:

| Aborting (legacy) | Preferred |
|-------------------|-----------|
| `file_open` | `try_file_open` / `try_read_to_string` / `try_write_string` |
| `map_get` (missing key) | `map_get_or(m, k, default)` |
| `process_spawn` (-1) | `try_process_spawn` → match Ok/Err |
| `process_wait` | `try_process_wait` → match Ok/Err |
| `tcp_*` failures | already return `NetResult` / `seal_result` |

Match `Ok` / `Err` instead of ignoring errors. Aborting builtins remain for short scripts.
