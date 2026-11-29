# Changelog

## Unreleased
- SEAL regex engine: `regex_match` / `regex_find` are now a real basic
  regex engine (literals, `.`, `* + ? {m,n}`, classes, groups with `|`,
  anchors, `\d \w \s` escapes) in both the interpreter and the C
  backend, with leftmost-first search semantics. The C backend used to
  do plain substring search.
- Fix: `seal_args_get` in generated C emitted `return ;` instead of
  `return "";`, which failed every native compile under
  `-Werror=return-mismatch` (a Python adjacent-string-literal gotcha in
  the emit call).
- `memcpy` ruling: `memcpy` is a reserved builtin (n array ELEMENTS,
  returns n) in both backends; the raw libc binding is `libc_memcpy`
  in `std/ffi`. Declaring a function or `extern` named `memcpy` is a
  check error. Extern calls now emit their C symbol verbatim (fixes
  `malloc`/`free` failing to link as `seal_malloc`/`seal_free`).
- Bare `true`/`false` literals parse as expressions in every position
  (the parser checked lowercase token kinds; the lexer emits `TRUE`/
  `FALSE`).

## 3.5.0 — Phase H tip
- Consolidates 3.1–3.4
- Current recommended tip

## 3.4.0 — OS primitives
## 3.3.0 — Collections
## 3.2.0 — Diagnostics
## 3.1.0 — Richer stdlib
## 3.0.0 — Production stable
## prior
