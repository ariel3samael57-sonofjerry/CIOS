# Changelog

## Unreleased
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
