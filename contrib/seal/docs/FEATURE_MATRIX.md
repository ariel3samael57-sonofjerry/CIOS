# SEAL 3.5.0 — Native vs interpreter matrix

| Feature | Interpreter | Native (C) |
|---------|:-----------:|:----------:|
| Core control flow / functions | ✓ | ✓ |
| Nested functions | ✓ | ✓ |
| `mod` blocks (`pub` fns callable by short name) | ✓ | ✓ |
| `memcpy` (n elements, returns n) | ✓ | ✓ (`seal_memcpy`) |
| `libc_memcpy` (raw libc, n bytes, returns ptr) | ✗ runtime error (extern) | ✓ (`memcpy`) |
| Structs | ✓ | ✓ |
| Enums (construction, values) | ✓ | ✗ raises |
| `match` on `Ok`/`Err` arms | ✓ | ✓ |
| `match` on other variants (`Some`, `None`, ...) | ✓ | ✗ raises |
| Strings (slice, format, upper, ...) | ✓ | ✓ |
| String concat (`+`) | ✓ | ✓ |
| Arrays + indexing | ✓ | ✓ |
| `for` over range / array literal | ✓ | ✓ |
| `for` over named array / other | ✓ | ✗ raises |
| `len()` of array literal | ✓ | ✓ |
| `len()` of named array / slice | ✓ | ✗ raises |
| Slices (`slice()`) | ✓ | ✗ interp-only |
| Pointers / `unsafe` / `&` `*` | ✓ | ✓ |
| `extern` FFI calls | ✗ runtime error | ✓ |
| `export` functions / C hosting | ✓ (called as normal fns) | ✓ (`.o` + `.h` via `sealc build`) |
| map/set/vec/buf | ✓ | ✓ |
| `map_keys` / `set_items` | ✓ | ✗ interp-only |
| Threads + mutex | ✓ | ✓ (pthread) |
| TCP sockets | ✓ | ✓ |
| `http_get` | ✓ | ✓ (`seal_http_get`) |
| `try_*` file I/O | ✓ | ✓ (except `try_file_open`: interp-only) |
| process/env/time/path | ✓ | ✓ |
| args (`args_count`/`args_get`) | ✓ | ✓ |
| json / regex / `hash_fnv` | ✓ | ✓ |
| `str_split` / `str_join` | ✓ | ✗ interp-only |
| `assert` / `assert_eq` | ✓ | ✗ interp-only |
| `dir_list` | ✓ | ✗ interp-only |
| `size_of` / `align_of` | ✓ | ✓ |
| REPL | ✓ | — |
| Leak tracking (`mem_*`) | ✓ | ✗ interp-only |

Legend: ✓ supported · ✗ raises = the native backend refuses with a
clear `SealError` (fail loudly, never silent wrong code) · ✗
interp-only = no C implementation; native use raises a clear
`SealError` · — not applicable.

The native backend is the stricter of the two by design: anything it
cannot compile correctly is an error at compile time, so a program
that compiles natively is one the backend actually supports. When in
doubt, run `sealc check` (both backends share the checker) and then
`sealc compile` to find out.
