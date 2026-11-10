# SEAL 2.0 — Native vs interpreter matrix

| Feature | Interpreter | Native (C) |
|---------|:-----------:|:----------:|
| Core control flow / functions | ✓ | ✓ |
| Structs / enums / match | ✓ | ✓ (match for seal_result) |
| Strings (slice, format, …) | ✓ | ✓ |
| try_* file I/O | ✓ | ✓ |
| map/set/vec (string keys, int/str vals) | ✓ | ✓ |
| Threads + mutex | ✓ | ✓ (pthread) |
| TCP sockets | ✓ | ✓ |
| process/env/time/path_exists | ✓ | ✓ |
| http_get | ✓ | — |
| Dynamic map_keys iteration | ✓ | limited |
| REPL | ✓ | — |
| Leak tracking (mem_*) | ✓ | — |

Legend: ✓ supported · — not in 2.0 native path
