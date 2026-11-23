# Memory ownership (since 1.4)

SEAL is **manual** (C-like). There is no GC in SEAL.

## Rules
1. **Who allocates frees.** `buf_new` → matching `buf_free`.
2. **No double free.** Second `buf_free` is a runtime error (interpreter).
3. **No use after free.** `buf_push` / `get` / `set` / `len` / `cap` after free abort.
4. **Native C** still uses malloc/realloc/free in the runtime; match `buf_free` with every `buf_new`.

## Interpreter tracking
| Builtin | Meaning |
|---------|---------|
| `mem_track(1\|0)` | enable/disable tracking |
| `mem_stats()` | live tracked buffers |
| `mem_leaks()` | same as stats (leaks at a point in time) |

At process exit, if any buffers remain live, sealc prints a warning.
