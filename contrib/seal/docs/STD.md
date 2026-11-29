# SEAL 3.5.0 standard surface

Most of SEAL's library surface is **builtins** implemented by the
runtime (interpreter and/or C backend). The `.seal` files under `std/`
are thin: declarations, conventions, and a few helpers on top of the
builtins. Prefer Result-style `try_*` APIs; see `docs/ERRORS.md`.

## `std/` modules

| Module | Contents |
|--------|----------|
| `std/fs` (`std/fs.seal`, also `std/fs/mod.seal`) | `read_to_string(path)`, `write_string(path, data)`, `exists(path)` — helpers over `file_*` builtins |
| `std/io` | `extern` declarations for `fopen`/`fclose`/`fread`/`fwrite` |
| `std/mem` | `mem_zero_len(n)` (placeholder helper) |
| `std/net` | no code — documents the `tcp_*` builtins |
| `std/os` | `extern` declarations for `write`/`exit`; documents `time_*`, `env_*`, `process_*`, `path_exists` |
| `std/ffi` | `extern` declarations for libc `libc_memcpy`, `memset`, `malloc`, `free`, `puts`, `strlen` |

Load them with `use "std/fs.seal";` or `use "std::fs";` (see
`docs/MODULES.md` for resolution rules).

## Builtins

Grouped by area. Arity is checked; calling a builtin with the wrong
number of arguments is a check error. Builtins marked **interp-only**
have no C-backend implementation: native compilation raises a clear
`SealError` (see `docs/FEATURE_MATRIX.md`).

### Core

| Builtin | Meaning |
|---------|---------|
| `len(x)` | length of an array or slice (native: array literals only) |
| `abs(x)`, `min(a, b)`, `max(a, b)` | integer math |
| `size_of(x)`, `align_of(x)` | size/alignment of a value or type name |
| `memcpy(dst, src, n)` | copies `n` array ELEMENTS (not bytes) from `src` to `dst` and returns `n` — same semantics in both backends (`seal_memcpy` natively). `memcpy` is a reserved builtin name: declaring a function or `extern` named `memcpy` is a check error. The raw libc byte-copy is `libc_memcpy` (see `std/ffi`). |
| `libc_memcpy(dst, src, n)` | raw libc `memcpy` from `std/ffi`: copies `n` BYTES, returns the `dst` pointer — **native-only** (extern calls are a runtime error in the interpreter). |
| `assert(cond)`, `assert_eq(a, b)` | test assertions — **interp-only** (`sealc test` runs the interpreter) |
| `print(x)` | statement, not a builtin: prints `Int`/`Bool`/`String`/`()` |

### Strings

`str_len`, `str_ptr`, `str_slice(s, a, b)`, `str_contains`,
`str_starts_with`, `str_ends_with`, `str_byte(s, i)`,
`str_replace(s, a, b)`, `str_format(fmt, arg)`, `str_upper`,
`str_lower`, `str_trim`. String `+` concatenates (see
`docs/LANGUAGE.md`).

`str_split(s, sep)` and `str_join(parts, sep)` are **interp-only**.

### Collections

| Family | Builtins |
|--------|----------|
| Buffers | `buf_new(cap)`, `buf_len`, `buf_cap`, `buf_push`, `buf_get`, `buf_set`, `buf_free` |
| Vectors | `vec_new(cap)`, `vec_push`, `vec_get`, `vec_len` (growable int vectors) |
| Maps | `map_new()`, `map_set`, `map_get`, `map_get_str`, `map_get_or`, `map_has`, `map_len`, `map_clear` |
| Sets | `set_new()`, `set_add`, `set_has`, `set_len` |

`map_keys(m)` and `set_items(s)` are **interp-only**. See
`examples/collections.seal`, `examples/native_collections.seal`.

### Slices

`slice(arr, start)` — **interp-only**. See `examples/slices.seal`.

### Files & paths

`file_open(path, mode)`, `file_read(f, n)`, `file_write(f, data)`,
`file_close(f)`, `file_exists(path)`, `file_remove(path)`,
`dir_create(path)`, `path_exists(path)`, `path_join(a, b)`.

`dir_list(path)` is **interp-only**. `try_file_open(path, mode)` is
**interp-only**; prefer `try_read_to_string` / `try_write_string`
(see below).

### Result-style I/O

`try_read_to_string(path)`, `try_write_string(path, data)`,
`try_process_spawn(cmd)`, `try_process_wait(pid)` — all return
`Result`; match `Ok`/`Err`. All are supported natively.

### Network

`tcp_connect(host, port)`, `tcp_listen(port)`, `tcp_accept(listener)`,
`tcp_send(sock, data)`, `tcp_recv(sock, n)`, `tcp_close(sock)`,
`http_get(url)` — all supported natively (`http_get` via
`seal_http_get` in the C runtime). See `examples/net_echo.seal`,
`examples/http_native.seal`.

### Process, env, time

`process_spawn(cmd)`, `process_wait(pid)`, `env_get(name)`,
`env_set(name, value)`, `time_now()`, `time_now_ms()` — all supported
natively.

### Text & data

`json_get(json, key)`, `json_has(json, key)`, `regex_match(pat, s)`,
`regex_find(pat, s)`, `hash_fnv(s)` (FNV-1a hash) — all supported
natively.

### Regex

`regex_match(pat, s)` is true when the pattern matches anywhere in `s`
(search semantics — anchor with `^...$` for a full match);
`regex_find(pat, s)` returns the first matched substring, or `""`.
Both backends share the same basic engine: literals, `.` (any char
except newline), `*`, `+`, `?`, `{m}`, `{m,}`, `{m,n}`, classes
`[a-z]`, `[^...]`, groups `(...)` with `|` alternation, anchors `^`
`$`, and escapes `\d \D \w \W \s \S \n \t \r` plus escaped
punctuation. Not supported: backreferences, lazy quantifiers (`*?`
reads as `*`), look-around, `\b`. An invalid pattern (unbalanced
parens/brackets, trailing backslash) never matches instead of raising.

### Args

`args_count()`, `args_get(i)` — program arguments (excluding argv[0]),
supported natively. Pass them after the file: `sealc run prog.seal hello`
makes `args_count()` 1 and `args_get(0)` `"hello"`; a compiled binary
takes argv normally.

### Threads

`mutex_new()`, `mutex_lock(m)`, `mutex_unlock(m)`,
`thread_spawn(fn)`, `thread_join(t)`, `thread_sleep_ms(ms)` —
pthreads natively. `thread_spawn` takes a zero-arg function.

### Memory tracking

`mem_track(1|0)`, `mem_stats()`, `mem_leaks()` — **interp-only**.
See `docs/MEMORY.md`.
