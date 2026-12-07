"""Freestanding C backend for Skynet v0.1 (codegen v2).

Compiles Skynet to freestanding C11 for the CIOS kernel: the planned
path from SPEC.md is bytecode VM (done, ``vm.c``), then this C codegen,
then a self-hosted compiler.

Usage::

    from skynet.codegen import generate
    c_source = generate(open("hello.sky").read())

The emitted C includes only the freestanding headers <stdint.h>,
<stddef.h> and <stdbool.h>, and calls no libc function. Values are
uniformly boxed: every expression produces a ``sky_value`` (a tagged
union), so lists, maps, results, closures and modules all flow through
the same runtime. Allocation is a bump allocator over one static arena
(``SKY_ARENA_SIZE``, default 4 MiB); nothing is ever freed.

Printing goes through runtime hooks the host provides
(``sky_print_i64``, ``sky_print_f64``, ``sky_print_str``,
``sky_print_bool``, ``sky_print_space``, ``sky_print_newline``); the
CIOS kernel wires them to serial output, and the tests define them
with printf. Two more hooks exist because freestanding C has no
number formatting: ``sky_format_f64`` (float -> shortest round-trip
text, as Python repr) and ``sky_parse_f64`` (parse a validated float
literal). Runtime faults go through ``sky_trap(msg, file, line, col)``,
which never returns: the host prints ``error: msg at file:line:col``
and exits (or halts). The entry point is ``void sky_main(void)``.

Type inference lives in ``skynet.checker`` (``TypeChecker``), shared
with `python -m skynet check`: types are inferred (parameters from
call sites and uses, returns from ``return`` statements, locals from
initializers); anything inconsistent is rejected. Container element
types are not tracked (a list is a list), so element mismatches are
runtime faults, not static errors -- matching the interpreter.

Supported in v2 (anything else raises CodegenError with the location):

- scalar values: int (int64_t), float (double), bool, strings (UTF-8
  with a stored length, so embedded NULs survive), unit
- lists, maps, ``Result`` (``Ok``/``Err``/``?``), indexing (read and
  write), member access, file imports (with re-exports)
- closures (including nested functions and self-reference), functions
  as values, recursion and mutual recursion
- ``let`` / ``let mut``, assignment (same type only), ``return``
- ``if`` / ``else if`` / ``else``, ``while``, ``for`` over
  ``range()``, lists, strings and maps (snapshot semantics, as the
  interpreter: mutating the iterable mid-loop does not affect it)
- ``break`` / ``continue``
- arithmetic ``+ - * / %`` on matching types (including string
  concatenation, list concatenation and float ``%``), comparisons
  (including string ordering and deep ``==``), ``and`` / ``or`` /
  ``not`` on bools
- all builtins: ``print``, ``str``, ``int``, ``float``, ``len``,
  ``push``, ``pop``, ``keys``, ``has``, ``get``, ``range``,
  ``typeof``, ``is_ok``, ``is_err``, ``unwrap``, ``unwrap_err``,
  ``assert``

Known v2 differences from the interpreter (all documented here):

- division or modulo by zero traps (``sky_trap``) instead of raising
  a Skynet error, with the same message and location; float results
  that are not finite trap the same way
- ``INT64_MIN / -1`` and ``-INT64_MIN`` trap "integer overflow" (the
  interpreter returns 2**63, which is outside int64); int ``+``/``-``/
  ``*`` overflow wraps mod 2**64 (the interpreter has arbitrary
  precision); ``int()`` of an out-of-range string or float traps
  "integer overflow" (the interpreter returns a big int)
- float ``%`` is computed by truncation (``x - trunc(x/y) * y``),
  which can differ from libm ``fmod`` in the last bit at large
  magnitudes
- the call-depth limit is 1000 nested calls (``SKY_MAX_CALL_DEPTH``);
  the interpreter's limit is Python's recursion limit, lower and
  fuzzier. Value nesting in display and equality is capped at 256
  (``SKY_MAX_NESTING``); deeper values trap "recursion limit exceeded"
- ``range()`` as a value is limited by the arena (default 4 MiB,
  about 170K elements); the 1M element cap still applies, and the
  ``for range()`` fast path does not allocate
- trap messages are C strings, so an ``assert`` message containing a
  NUL byte is truncated at the first NUL
- forward references to functions compile (C allows them); the
  interpreter would fail only if the call executed before the
  definition
- the stdlib modules ``ai``, ``hash``, ``proc`` and ``linalg`` are interpreter-only
  and are rejected with a clear error. ``import "fs"`` is accepted for
  the members the backend lowers to host hooks (job #2552):

  * ``fs.exists(path)``: ``int sky_vfs_exists(const char *path,
    int64_t len, const char **err, int64_t *err_len)`` returns 1/0 for
    ``Ok(true/false)`` or -1 with an error message for ``Err``.
  * ``fs.read_text(path)``: ``int sky_vfs_read_text(path, len,
    const char **out, int64_t *out_len, err, err_len)`` returns 0 and the
    file text (copied by the runtime) or -1 with an error.
  * ``fs.write_text(path, content)``: ``int sky_vfs_write_text(path, len,
    const char *data, int64_t data_len, err, err_len)`` returns 0 for
    ``Ok(())`` or -1 with an error.

  Before calling a hook, the runtime refuses credential-like basenames
  (``.env``, ``*.pem``, ``*secret*`` ... the rules of
  ``stdlib_fs._is_secret_name``) with the interpreter's message. It checks
  the path as written; the host must still resolve the path and enforce
  the rest of the policy the interpreter applies: secret names after
  resolution, protected prefixes, the write root
  (``SKYNET_FS_WRITE_ROOT``), the 2 MiB read limit and UTF-8 checks. Any
  other ``fs`` member is rejected. The hooks are declared only when
  ``fs`` is imported.
  Native modules are not re-exported through file modules.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from skynet.ast import (
    Assign,
    Binary,
    Block,
    BoolLit,
    Break,
    Call,
    Continue,
    ErrLit,
    ExprStmt,
    FloatLit,
    FnExpr,
    FnStmt,
    For,
    If,
    Import,
    Index,
    IntLit,
    Let,
    ListLit,
    MapLit,
    Member,
    Name,
    Node,
    OkLit,
    Program,
    Return,
    StrLit,
    TryOp,
    Unary,
    UnitLit,
    While,
)
from skynet.checker import (
    INT64_MAX,
    CheckError,
    TypeChecker,
    _BUILTINS,
    _ModuleInfo,
)
from skynet.errors import SkynetError
from skynet.parser import parse_source

__all__ = ["CodegenError", "generate"]


class CodegenError(CheckError):
    """The program uses something the C backend cannot lower yet."""


_C_KEYWORDS = {
    "auto", "break", "case", "char", "const", "continue", "default", "do",
    "double", "else", "enum", "extern", "float", "for", "goto", "if",
    "inline", "int", "long", "register", "restrict", "return", "short",
    "signed", "sizeof", "static", "struct", "switch", "typedef", "union",
    "unsigned", "void", "volatile", "while", "_Alignas", "_Alignof",
    "_Atomic", "_Bool", "_Generic", "_Noreturn", "_Static_assert",
    "_Thread_local",
}


def _c_name(name: str) -> str:
    """A Skynet name as a C identifier (C keywords get a prefix)."""
    return f"sky_{name}" if name in _C_KEYWORDS else name


def _c_str(value: str) -> str:
    """A Skynet string as a C string literal."""
    out = ['"']
    for ch in value:
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20:
            out.append(f"\\{ord(ch):03o}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _c_int(value: int) -> str:
    """An int64 as a C literal (INT64_MIN has no direct literal)."""
    if value == -(2**63):
        return "(-9223372036854775807LL - 1LL)"
    return f"{value}LL"


# ---------------------------------------------------------------------------
# Runtime prologue: the boxed-value runtime, emitted verbatim ahead of the
# generated program. Freestanding C11: no libc calls, no headers beyond
# <stdint.h>, <stddef.h>, <stdbool.h>. All functions are non-static so a
# generated program that never uses a helper still compiles clean under
# -Wall -Wextra (no "defined but not used" warnings).
# ---------------------------------------------------------------------------

_RUNTIME = r"""#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#ifndef SKY_ARENA_SIZE
#define SKY_ARENA_SIZE (4 * 1024 * 1024)
#endif
#ifndef SKY_MAX_CALL_DEPTH
#define SKY_MAX_CALL_DEPTH 1000
#endif
#ifndef SKY_MAX_NESTING
#define SKY_MAX_NESTING 256
#endif

/* Host hooks: the harness or kernel implements these. sky_trap never
 * returns. sky_format_f64 writes a NUL-terminated shortest round-trip
 * representation (as Python repr: "4.0", not "4"). sky_parse_f64 parses
 * a pre-validated float literal and returns false unless the result is
 * finite. */
extern void sky_print_i64(int64_t v);
extern void sky_print_f64(double v);
extern void sky_print_str(const char *v, int64_t len);
extern void sky_print_bool(bool v);
extern void sky_print_space(void);
extern void sky_print_newline(void);
extern void sky_trap(const char *msg, const char *file, int line, int col);
extern void sky_format_f64(double v, char *buf, int64_t size);
extern bool sky_parse_f64(const char *s, int64_t len, double *out);

/* The main file's name, for errors that carry no location (the
 * interpreter reports those as "error: msg at <file>"). */
const char *sky_main_file = "<input>";

/* Arena: one bump-allocated block; nothing is ever freed. */
char sky_arena[SKY_ARENA_SIZE];
int64_t sky_arena_used = 0;
int64_t sky_call_depth = 0;
/* The current call site, set by sky_call before dispatch: builtins
 * report their faults there, as the interpreter attaches builtin
 * errors to the call node. */
const char *sky_call_file = (const char *)0;
int sky_call_line = 0;
int sky_call_col = 0;

void *sky_alloc(int64_t size) {
    int64_t aligned = (size + 7) & ~(int64_t)7;
    if (aligned < 0 || aligned > (int64_t)SKY_ARENA_SIZE - sky_arena_used) {
        sky_trap("out of memory", (const char *)0, 0, 0);
    }
    void *p = (void *)(sky_arena + sky_arena_used);
    sky_arena_used += aligned;
    return p;
}

typedef struct sky_value sky_value;
typedef struct sky_list sky_list;
typedef struct sky_map sky_map;
typedef struct sky_result sky_result;
typedef struct sky_closure sky_closure;
typedef struct sky_module sky_module;

typedef struct { const char *data; int64_t len; } sky_str;

typedef enum {
    SKY_INT, SKY_FLOAT, SKY_BOOL, SKY_STR, SKY_LIST, SKY_MAP,
    SKY_RESULT, SKY_FN, SKY_UNIT, SKY_MODULE
} sky_tag;

struct sky_value {
    sky_tag tag;
    union {
        int64_t i;
        double f;
        bool b;
        sky_str s;
        sky_list *list;
        sky_map *map;
        sky_result *result;
        sky_closure *closure;
        sky_module *module;
    } as;
};

struct sky_list { sky_value *items; int64_t len; int64_t cap; };
struct sky_map { sky_value *keys; sky_value *values; int64_t len; int64_t cap; };
struct sky_result { bool ok; sky_value value; };
typedef sky_value (*sky_cfn)(void *env, sky_value *args, int64_t nargs);
struct sky_closure {
    sky_cfn fn;
    void *env;
    int64_t arity;  /* -1: the callee checks its own arity (builtins) */
    const char *name;  /* NULL for anonymous closures */
};
typedef struct {
    const char *name;
    sky_value *slot;       /* binding: address of the global (else NULL) */
    bool *init;            /* binding: address of the init flag */
    sky_closure *closure;  /* function member: the singleton (else NULL) */
    sky_module *module;    /* re-exported module (else NULL) */
} sky_member;
struct sky_module {
    const char *name;  /* the file stem, as the interpreter reports it */
    sky_member *members;
    int64_t count;
};
/* A captured variable: a heap cell shared between the defining scope
 * and the closure. `init` is false until the binding's initializer
 * has run, so a closure called during its own initializer faults
 * "undefined name" instead of reading a zero. */
typedef struct { sky_value value; bool init; } sky_cell;
typedef struct { char *buf; int64_t len; int64_t cap; } sky_buf;

sky_value sky_int(int64_t v) { sky_value r; r.tag = SKY_INT; r.as.i = v; return r; }
sky_value sky_float(double v) { sky_value r; r.tag = SKY_FLOAT; r.as.f = v; return r; }
sky_value sky_bool(bool v) { sky_value r; r.tag = SKY_BOOL; r.as.b = v; return r; }
sky_value sky_unit(void) { sky_value r; r.tag = SKY_UNIT; r.as.i = 0; return r; }
sky_value sky_str_value(const char *data, int64_t len) { sky_value r; r.tag = SKY_STR; r.as.s.data = data; r.as.s.len = len; return r; }
sky_value sky_list_value(sky_list *l) { sky_value r; r.tag = SKY_LIST; r.as.list = l; return r; }
sky_value sky_map_value(sky_map *m) { sky_value r; r.tag = SKY_MAP; r.as.map = m; return r; }
sky_value sky_result_value(bool ok, sky_value v) {
    sky_result *r = (sky_result *)sky_alloc((int64_t)sizeof(sky_result));
    r->ok = ok; r->value = v;
    sky_value out; out.tag = SKY_RESULT; out.as.result = r; return out;
}
sky_value sky_fn_value(sky_closure *c) { sky_value r; r.tag = SKY_FN; r.as.closure = c; return r; }
sky_value sky_module_value(sky_module *m) { sky_value r; r.tag = SKY_MODULE; r.as.module = m; return r; }
sky_cell *sky_alloc_cell(void) {
    sky_cell *c = (sky_cell *)sky_alloc((int64_t)sizeof(sky_cell));
    c->value = sky_unit(); c->init = false; return c;
}

const char *sky_type_name(sky_tag tag) {
    switch (tag) {
        case SKY_INT: return "int";
        case SKY_FLOAT: return "float";
        case SKY_BOOL: return "bool";
        case SKY_STR: return "str";
        case SKY_LIST: return "list";
        case SKY_MAP: return "map";
        case SKY_RESULT: return "result";
        case SKY_FN: return "fn";
        case SKY_UNIT: return "unit";
        case SKY_MODULE: return "module";
    }
    return "?";
}
bool sky_is_finite(double v) {
    return v == v && v <= 1.7976931348623157e308 && v >= -1.7976931348623157e308;
}
int64_t sky_cstr_len(const char *s) {
    int64_t n = 0;
    while (s[n] != '\0') n++;
    return n;
}
bool sky_cstr_eq(const char *a, const char *b) {
    int64_t i = 0;
    while (a[i] != '\0' && b[i] != '\0') {
        if (a[i] != b[i]) return false;
        i++;
    }
    return a[i] == b[i];
}
void sky_trap_recursion(void) {
    sky_trap("recursion limit exceeded", sky_main_file, 0, 0);
}

/* Byte length of the code point starting at data[i] (1 for a bad byte:
 * strings are valid UTF-8 by construction, this is defensive). */
int64_t sky_utf8_step(const char *data, int64_t len, int64_t i) {
    unsigned char c = (unsigned char)data[i];
    int64_t step = 1;
    if ((c & 0xE0) == 0xC0) step = 2;
    else if ((c & 0xF0) == 0xE0) step = 3;
    else if ((c & 0xF8) == 0xF0) step = 4;
    if (i + step > len) step = 1;
    return step;
}
int64_t sky_str_codepoints(sky_str s) {
    int64_t n = 0;
    int64_t i = 0;
    while (i < s.len) { i += sky_utf8_step(s.data, s.len, i); n++; }
    return n;
}
bool sky_str_eq(sky_str a, sky_str b) {
    if (a.len != b.len) return false;
    for (int64_t i = 0; i < a.len; i++) if (a.data[i] != b.data[i]) return false;
    return true;
}
/* Byte-wise ordering: UTF-8 preserves code-point order, so this
 * matches Python str comparison. */
int sky_str_cmp(sky_str a, sky_str b) {
    int64_t n = a.len < b.len ? a.len : b.len;
    for (int64_t i = 0; i < n; i++) {
        unsigned char ca = (unsigned char)a.data[i];
        unsigned char cb = (unsigned char)b.data[i];
        if (ca != cb) return ca < cb ? -1 : 1;
    }
    if (a.len == b.len) return 0;
    return a.len < b.len ? -1 : 1;
}
sky_str sky_str_concat(sky_str a, sky_str b) {
    int64_t len = a.len + b.len;
    char *buf = (char *)sky_alloc(len + 1);
    for (int64_t i = 0; i < a.len; i++) buf[i] = a.data[i];
    for (int64_t i = 0; i < b.len; i++) buf[a.len + i] = b.data[i];
    buf[len] = '\0';
    sky_str out; out.data = buf; out.len = len; return out;
}
sky_str sky_str_char_at(sky_str s, int64_t idx, const char *file, int line, int col) {
    int64_t i = 0;
    int64_t n = 0;
    while (i < s.len) {
        int64_t step = sky_utf8_step(s.data, s.len, i);
        if (n == idx) {
            char *buf = (char *)sky_alloc(step + 1);
            for (int64_t j = 0; j < step; j++) buf[j] = s.data[i + j];
            buf[step] = '\0';
            sky_str out; out.data = buf; out.len = step; return out;
        }
        i += step; n++;
    }
    sky_trap("string index out of range", file, line, col);
    sky_str out; out.data = ""; out.len = 0; return out;
}

void sky_buf_init(sky_buf *b) {
    b->cap = 64; b->len = 0;
    b->buf = (char *)sky_alloc(64);
}
void sky_buf_grow(sky_buf *b, int64_t need) {
    if (b->len + need <= b->cap) return;
    int64_t ncap = b->cap * 2;
    while (ncap < b->len + need) ncap *= 2;
    char *nb = (char *)sky_alloc(ncap);
    for (int64_t i = 0; i < b->len; i++) nb[i] = b->buf[i];
    b->buf = nb; b->cap = ncap;
}
void sky_buf_putc(sky_buf *b, char c) { sky_buf_grow(b, 1); b->buf[b->len++] = c; }
void sky_buf_putn(sky_buf *b, const char *s, int64_t len) {
    sky_buf_grow(b, len);
    for (int64_t i = 0; i < len; i++) b->buf[b->len++] = s[i];
}
void sky_buf_puts(sky_buf *b, const char *s) { sky_buf_putn(b, s, sky_cstr_len(s)); }
void sky_buf_puti(sky_buf *b, int64_t v) {
    char tmp[32];
    int64_t n = 0;
    bool neg = v < 0;
    uint64_t u = neg ? (uint64_t)(-(v + 1)) + 1 : (uint64_t)v;
    do { tmp[n++] = (char)('0' + (int)(u % 10)); u /= 10; } while (u > 0);
    if (neg) sky_buf_putc(b, '-');
    while (n > 0) sky_buf_putc(b, tmp[--n]);
}
void sky_buf_putf(sky_buf *b, double v) {
    char tmp[64];
    sky_format_f64(v, tmp, 64);
    sky_buf_puts(b, tmp);
}
void sky_buf_put_debug_str(sky_buf *b, sky_str s) {
    sky_buf_putc(b, '"');
    for (int64_t i = 0; i < s.len; i++) {
        char c = s.data[i];
        if (c == '\n') sky_buf_puts(b, "\\n");
        else if (c == '\r') sky_buf_puts(b, "\\r");
        else if (c == '\t') sky_buf_puts(b, "\\t");
        else if (c == '"') sky_buf_puts(b, "\\\"");
        else if (c == '\\') sky_buf_puts(b, "\\\\");
        else sky_buf_putc(b, c);
    }
    sky_buf_putc(b, '"');
}
/* Debug form, as the interpreter's debug(): containers recurse, cycles
 * print as [...] / {...} / Ok(...) / Err(...). `seen` holds the
 * containers on the current path (indexed by depth). */
void sky_buf_put_value(sky_buf *b, sky_value v, sky_value *seen, int64_t depth) {
    if (depth > SKY_MAX_NESTING) sky_trap_recursion();
    switch (v.tag) {
        case SKY_INT: sky_buf_puti(b, v.as.i); return;
        case SKY_FLOAT: sky_buf_putf(b, v.as.f); return;
        case SKY_BOOL: sky_buf_puts(b, v.as.b ? "true" : "false"); return;
        case SKY_STR: sky_buf_put_debug_str(b, v.as.s); return;
        case SKY_UNIT: sky_buf_puts(b, "()"); return;
        case SKY_FN:
            sky_buf_puts(b, "<fn");
            if (v.as.closure->name != (const char *)0) {
                sky_buf_putc(b, ' ');
                sky_buf_puts(b, v.as.closure->name);
            }
            sky_buf_putc(b, '>');
            return;
        case SKY_MODULE:
            sky_buf_puts(b, "<module ");
            sky_buf_puts(b, v.as.module->name);
            sky_buf_putc(b, '>');
            return;
        case SKY_LIST: {
            for (int64_t i = 0; i < depth; i++) {
                if (seen[i].tag == SKY_LIST && seen[i].as.list == v.as.list) {
                    sky_buf_puts(b, "[...]"); return;
                }
            }
            seen[depth] = v;
            sky_buf_putc(b, '[');
            for (int64_t i = 0; i < v.as.list->len; i++) {
                if (i > 0) sky_buf_puts(b, ", ");
                sky_buf_put_value(b, v.as.list->items[i], seen, depth + 1);
            }
            sky_buf_putc(b, ']');
            return;
        }
        case SKY_MAP: {
            for (int64_t i = 0; i < depth; i++) {
                if (seen[i].tag == SKY_MAP && seen[i].as.map == v.as.map) {
                    sky_buf_puts(b, "{...}"); return;
                }
            }
            seen[depth] = v;
            sky_buf_putc(b, '{');
            for (int64_t i = 0; i < v.as.map->len; i++) {
                if (i > 0) sky_buf_puts(b, ", ");
                sky_buf_put_value(b, v.as.map->keys[i], seen, depth + 1);
                sky_buf_puts(b, ": ");
                sky_buf_put_value(b, v.as.map->values[i], seen, depth + 1);
            }
            sky_buf_putc(b, '}');
            return;
        }
        case SKY_RESULT: {
            for (int64_t i = 0; i < depth; i++) {
                if (seen[i].tag == SKY_RESULT && seen[i].as.result == v.as.result) {
                    sky_buf_puts(b, v.as.result->ok ? "Ok(...)" : "Err(...)");
                    return;
                }
            }
            seen[depth] = v;
            sky_buf_puts(b, v.as.result->ok ? "Ok(" : "Err(");
            sky_buf_put_value(b, v.as.result->value, seen, depth + 1);
            sky_buf_putc(b, ')');
            return;
        }
    }
}
/* Display form, as the interpreter's display(): a bare string prints
 * raw, everything else in debug form. */
sky_str sky_display_string(sky_value v) {
    if (v.tag == SKY_STR) return v.as.s;
    sky_buf b; sky_buf_init(&b);
    sky_value *seen = (sky_value *)sky_alloc((int64_t)sizeof(sky_value) * (SKY_MAX_NESTING + 1));
    sky_buf_put_value(&b, v, seen, 0);
    sky_buf_putc(&b, '\0');
    sky_str out; out.data = b.buf; out.len = b.len - 1; return out;
}
void sky_print_value(sky_value v) {
    switch (v.tag) {
        case SKY_INT: sky_print_i64(v.as.i); return;
        case SKY_FLOAT: sky_print_f64(v.as.f); return;
        case SKY_BOOL: sky_print_bool(v.as.b); return;
        case SKY_STR: sky_print_str(v.as.s.data, v.as.s.len); return;
        default: {
            sky_str s = sky_display_string(v);
            sky_print_str(s.data, s.len);
            return;
        }
    }
}
"""


_RUNTIME2 = r"""
/* Trap helpers: the interpreter's fault messages, built at runtime. */
void sky_trap_apply(const char *op, sky_value a, sky_value b, const char *file, int line, int col) {
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, "cannot apply '");
    sky_buf_puts(&bf, op);
    sky_buf_puts(&bf, "' to ");
    sky_buf_puts(&bf, sky_type_name(a.tag));
    sky_buf_puts(&bf, " and ");
    sky_buf_puts(&bf, sky_type_name(b.tag));
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, file, line, col);
}
void sky_trap_compare(sky_value a, sky_value b, const char *file, int line, int col) {
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, "cannot compare ");
    sky_buf_puts(&bf, sky_type_name(a.tag));
    sky_buf_puts(&bf, " and ");
    sky_buf_puts(&bf, sky_type_name(b.tag));
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, file, line, col);
}
void sky_trap_undefined(const char *name, const char *file, int line, int col) {
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, "undefined name '");
    sky_buf_puts(&bf, name);
    sky_buf_puts(&bf, "'");
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, file, line, col);
}
sky_str sky_missing_key_str(sky_value key) {
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, "missing key ");
    sky_value *seen = (sky_value *)sky_alloc((int64_t)sizeof(sky_value) * (SKY_MAX_NESTING + 1));
    sky_buf_put_value(&bf, key, seen, 0);
    sky_buf_putc(&bf, '\0');
    sky_str out; out.data = bf.buf; out.len = bf.len - 1; return out;
}
void sky_trap_missing_key(sky_value key, const char *file, int line, int col) {
    sky_str s = sky_missing_key_str(key);
    sky_trap(s.data, file, line, col);
}
/* "unwrap of ..." / "unwrap_err of ...", at the call site. */
void sky_trap_of(const char *what, sky_value v) {
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, what);
    sky_value *seen = (sky_value *)sky_alloc((int64_t)sizeof(sky_value) * (SKY_MAX_NESTING + 1));
    sky_buf_put_value(&bf, v, seen, 0);
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, sky_call_file, sky_call_line, sky_call_col);
}
void sky_trap_invalid_number(const char *what, sky_str s) {
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, what);
    sky_buf_put_debug_str(&bf, s);
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, sky_call_file, sky_call_line, sky_call_col);
}
void sky_bi_arity(const char *name, int64_t nargs, int64_t expected) {
    if (nargs != expected) {
        sky_buf bf; sky_buf_init(&bf);
        sky_buf_puts(&bf, name);
        sky_buf_puts(&bf, "() expected ");
        sky_buf_puti(&bf, expected);
        sky_buf_puts(&bf, expected == 1 ? " argument, got " : " arguments, got ");
        sky_buf_puti(&bf, nargs);
        sky_buf_putc(&bf, '\0');
        sky_trap(bf.buf, sky_call_file, sky_call_line, sky_call_col);
    }
}
void sky_bi_arity_range(const char *name, int64_t nargs, int64_t lo, int64_t hi) {
    if (nargs < lo || nargs > hi) {
        sky_buf bf; sky_buf_init(&bf);
        sky_buf_puts(&bf, name);
        sky_buf_puts(&bf, "() expected ");
        sky_buf_puti(&bf, lo);
        sky_buf_puts(&bf, " or ");
        sky_buf_puti(&bf, hi);
        sky_buf_puts(&bf, " arguments, got ");
        sky_buf_puti(&bf, nargs);
        sky_buf_putc(&bf, '\0');
        sky_trap(bf.buf, sky_call_file, sky_call_line, sky_call_col);
    }
}
/* "<msg><type>", e.g. "len() expects str, list, or map, got int". */
void sky_bi_type_trap(const char *msg, sky_value v) {
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, msg);
    sky_buf_puts(&bf, sky_type_name(v.tag));
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, sky_call_file, sky_call_line, sky_call_col);
}
void sky_bi_convert_trap(sky_value v, const char *target) {
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, "cannot convert ");
    sky_buf_puts(&bf, sky_type_name(v.tag));
    sky_buf_puts(&bf, " to ");
    sky_buf_puts(&bf, target);
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, sky_call_file, sky_call_line, sky_call_col);
}

sky_list *sky_list_new(int64_t cap) {
    sky_list *l = (sky_list *)sky_alloc((int64_t)sizeof(sky_list));
    l->len = 0;
    l->cap = cap > 0 ? cap : 4;
    l->items = (sky_value *)sky_alloc((int64_t)sizeof(sky_value) * l->cap);
    return l;
}
void sky_list_push(sky_list *l, sky_value v) {
    if (l->len == l->cap) {
        int64_t ncap = l->cap * 2;
        if (ncap <= l->cap) sky_trap("out of memory", (const char *)0, 0, 0);
        sky_value *nitems = (sky_value *)sky_alloc((int64_t)sizeof(sky_value) * ncap);
        for (int64_t i = 0; i < l->len; i++) nitems[i] = l->items[i];
        l->items = nitems; l->cap = ncap;
    }
    l->items[l->len++] = v;
}
sky_list *sky_list_concat(sky_list *a, sky_list *b) {
    sky_list *out = sky_list_new(a->len + b->len);
    for (int64_t i = 0; i < a->len; i++) sky_list_push(out, a->items[i]);
    for (int64_t i = 0; i < b->len; i++) sky_list_push(out, b->items[i]);
    return out;
}
/* Map keys are tagged by type: int 1 and bool true are different keys. */
bool sky_map_key_eq(sky_value a, sky_value b) {
    if (a.tag != b.tag) return false;
    switch (a.tag) {
        case SKY_INT: return a.as.i == b.as.i;
        case SKY_BOOL: return a.as.b == b.as.b;
        case SKY_STR: return sky_str_eq(a.as.s, b.as.s);
        default: return false;
    }
}
sky_map *sky_map_new(int64_t cap) {
    sky_map *m = (sky_map *)sky_alloc((int64_t)sizeof(sky_map));
    m->len = 0;
    m->cap = cap > 0 ? cap : 4;
    m->keys = (sky_value *)sky_alloc((int64_t)sizeof(sky_value) * m->cap);
    m->values = (sky_value *)sky_alloc((int64_t)sizeof(sky_value) * m->cap);
    return m;
}
int64_t sky_map_find(sky_map *m, sky_value key) {
    for (int64_t i = 0; i < m->len; i++) {
        if (sky_map_key_eq(m->keys[i], key)) return i;
    }
    return -1;
}
void sky_map_set(sky_map *m, sky_value key, sky_value value) {
    int64_t i = sky_map_find(m, key);
    if (i >= 0) { m->values[i] = value; return; }
    if (m->len == m->cap) {
        int64_t ncap = m->cap * 2;
        if (ncap <= m->cap) sky_trap("out of memory", (const char *)0, 0, 0);
        sky_value *nk = (sky_value *)sky_alloc((int64_t)sizeof(sky_value) * ncap);
        sky_value *nv = (sky_value *)sky_alloc((int64_t)sizeof(sky_value) * ncap);
        for (int64_t j = 0; j < m->len; j++) { nk[j] = m->keys[j]; nv[j] = m->values[j]; }
        m->keys = nk; m->values = nv; m->cap = ncap;
    }
    m->keys[m->len] = key; m->values[m->len] = value; m->len++;
}

/* Structural equality, as the interpreter's values_equal(): different
 * types are a fault at any depth, not false; functions and modules
 * compare by identity; maps compare order-independently. */
bool sky_values_equal(sky_value a, sky_value b, sky_value *seen_a, sky_value *seen_b, int64_t depth, const char *file, int line, int col) {
    if (depth > SKY_MAX_NESTING) sky_trap_recursion();
    if (a.tag == SKY_LIST && b.tag == SKY_LIST && a.as.list == b.as.list) return true;
    if (a.tag == SKY_MAP && b.tag == SKY_MAP && a.as.map == b.as.map) return true;
    if (a.tag == SKY_RESULT && b.tag == SKY_RESULT && a.as.result == b.as.result) return true;
    if (a.tag == SKY_FN && b.tag == SKY_FN) return a.as.closure == b.as.closure;
    if (a.tag == SKY_MODULE && b.tag == SKY_MODULE) return a.as.module == b.as.module;
    if (a.tag != b.tag) {
        sky_trap_compare(a, b, file, line, col);
        return false;
    }
    switch (a.tag) {
        case SKY_INT: return a.as.i == b.as.i;
        case SKY_FLOAT: return a.as.f == b.as.f;
        case SKY_BOOL: return a.as.b == b.as.b;
        case SKY_STR: return sky_str_eq(a.as.s, b.as.s);
        case SKY_UNIT: return true;
        case SKY_LIST: {
            for (int64_t i = 0; i < depth; i++) {
                if (seen_a[i].tag == SKY_LIST && seen_a[i].as.list == a.as.list
                    && seen_b[i].as.list == b.as.list) return true;
            }
            if (a.as.list->len != b.as.list->len) return false;
            seen_a[depth] = a; seen_b[depth] = b;
            for (int64_t i = 0; i < a.as.list->len; i++) {
                if (!sky_values_equal(a.as.list->items[i], b.as.list->items[i], seen_a, seen_b, depth + 1, file, line, col)) return false;
            }
            return true;
        }
        case SKY_MAP: {
            for (int64_t i = 0; i < depth; i++) {
                if (seen_a[i].tag == SKY_MAP && seen_a[i].as.map == a.as.map
                    && seen_b[i].as.map == b.as.map) return true;
            }
            if (a.as.map->len != b.as.map->len) return false;
            seen_a[depth] = a; seen_b[depth] = b;
            for (int64_t i = 0; i < a.as.map->len; i++) {
                int64_t j = sky_map_find(b.as.map, a.as.map->keys[i]);
                if (j < 0) return false;
                if (!sky_values_equal(a.as.map->values[i], b.as.map->values[j], seen_a, seen_b, depth + 1, file, line, col)) return false;
            }
            return true;
        }
        case SKY_RESULT: {
            if (a.as.result->ok != b.as.result->ok) return false;
            for (int64_t i = 0; i < depth; i++) {
                if (seen_a[i].tag == SKY_RESULT && seen_a[i].as.result == a.as.result
                    && seen_b[i].as.result == b.as.result) return true;
            }
            seen_a[depth] = a; seen_b[depth] = b;
            return sky_values_equal(a.as.result->value, b.as.result->value, seen_a, seen_b, depth + 1, file, line, col);
        }
        default: return false;
    }
}
bool sky_eq(sky_value a, sky_value b, const char *file, int line, int col) {
    sky_value *seen_a = (sky_value *)sky_alloc((int64_t)sizeof(sky_value) * (SKY_MAX_NESTING + 1));
    sky_value *seen_b = (sky_value *)sky_alloc((int64_t)sizeof(sky_value) * (SKY_MAX_NESTING + 1));
    return sky_values_equal(a, b, seen_a, seen_b, 0, file, line, col);
}

sky_value sky_index(sky_value obj, sky_value idx, const char *file, int line, int col) {
    if (obj.tag == SKY_LIST) {
        if (idx.tag != SKY_INT) sky_trap("list index must be int", file, line, col);
        if (idx.as.i < 0 || idx.as.i >= obj.as.list->len) sky_trap("list index out of range", file, line, col);
        return obj.as.list->items[idx.as.i];
    }
    if (obj.tag == SKY_STR) {
        if (idx.tag != SKY_INT) sky_trap("string index must be int", file, line, col);
        sky_str ch = sky_str_char_at(obj.as.s, idx.as.i, file, line, col);
        return sky_str_value(ch.data, ch.len);
    }
    if (obj.tag == SKY_MAP) {
        if (idx.tag != SKY_INT && idx.tag != SKY_BOOL && idx.tag != SKY_STR) {
            sky_trap("map key must be int, bool, or str", file, line, col);
        }
        int64_t i = sky_map_find(obj.as.map, idx);
        if (i < 0) sky_trap_missing_key(idx, file, line, col);
        return obj.as.map->values[i];
    }
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, "cannot index ");
    sky_buf_puts(&bf, sky_type_name(obj.tag));
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, file, line, col);
    return sky_unit();
}
void sky_index_set(sky_value obj, sky_value idx, sky_value value, const char *file, int line, int col) {
    if (obj.tag == SKY_STR) sky_trap("strings are immutable", file, line, col);
    if (obj.tag == SKY_LIST) {
        if (idx.tag != SKY_INT) sky_trap("list index must be int", file, line, col);
        if (idx.as.i < 0 || idx.as.i >= obj.as.list->len) sky_trap("list index out of range", file, line, col);
        obj.as.list->items[idx.as.i] = value;
        return;
    }
    if (obj.tag == SKY_MAP) {
        if (idx.tag != SKY_INT && idx.tag != SKY_BOOL && idx.tag != SKY_STR) {
            sky_trap("map key must be int, bool, or str", file, line, col);
        }
        sky_map_set(obj.as.map, idx, value);
        return;
    }
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, "cannot index ");
    sky_buf_puts(&bf, sky_type_name(obj.tag));
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, file, line, col);
}

/* Arithmetic: int ops wrap mod 2**64 (unsigned arithmetic, defined);
 * float ops trap when the result is not finite. */
sky_value sky_add(sky_value a, sky_value b, const char *file, int line, int col) {
    if (a.tag == SKY_INT && b.tag == SKY_INT) {
        return sky_int((int64_t)((uint64_t)a.as.i + (uint64_t)b.as.i));
    }
    if (a.tag == SKY_FLOAT && b.tag == SKY_FLOAT) {
        double r = a.as.f + b.as.f;
        if (!sky_is_finite(r)) sky_trap("float result is not finite", file, line, col);
        return sky_float(r);
    }
    if (a.tag == SKY_STR && b.tag == SKY_STR) {
        sky_str s = sky_str_concat(a.as.s, b.as.s);
        return sky_str_value(s.data, s.len);
    }
    if (a.tag == SKY_LIST && b.tag == SKY_LIST) {
        return sky_list_value(sky_list_concat(a.as.list, b.as.list));
    }
    sky_trap_apply("+", a, b, file, line, col);
    return sky_unit();
}
sky_value sky_sub(sky_value a, sky_value b, const char *file, int line, int col) {
    if (a.tag == SKY_INT && b.tag == SKY_INT) {
        return sky_int((int64_t)((uint64_t)a.as.i - (uint64_t)b.as.i));
    }
    if (a.tag == SKY_FLOAT && b.tag == SKY_FLOAT) {
        double r = a.as.f - b.as.f;
        if (!sky_is_finite(r)) sky_trap("float result is not finite", file, line, col);
        return sky_float(r);
    }
    sky_trap_apply("-", a, b, file, line, col);
    return sky_unit();
}
sky_value sky_mul(sky_value a, sky_value b, const char *file, int line, int col) {
    if (a.tag == SKY_INT && b.tag == SKY_INT) {
        return sky_int((int64_t)((uint64_t)a.as.i * (uint64_t)b.as.i));
    }
    if (a.tag == SKY_FLOAT && b.tag == SKY_FLOAT) {
        double r = a.as.f * b.as.f;
        if (!sky_is_finite(r)) sky_trap("float result is not finite", file, line, col);
        return sky_float(r);
    }
    sky_trap_apply("*", a, b, file, line, col);
    return sky_unit();
}
sky_value sky_div(sky_value a, sky_value b, const char *file, int line, int col) {
    if (a.tag == SKY_INT && b.tag == SKY_INT) {
        if (b.as.i == 0) sky_trap("division by zero", file, line, col);
        if (a.as.i == (-9223372036854775807LL - 1) && b.as.i == -1) {
            sky_trap("integer overflow", file, line, col);
        }
        return sky_int(a.as.i / b.as.i);
    }
    if (a.tag == SKY_FLOAT && b.tag == SKY_FLOAT) {
        if (b.as.f == 0.0) sky_trap("division by zero", file, line, col);
        double r = a.as.f / b.as.f;
        if (!sky_is_finite(r)) sky_trap("float result is not finite", file, line, col);
        return sky_float(r);
    }
    sky_trap_apply("/", a, b, file, line, col);
    return sky_unit();
}
sky_value sky_mod(sky_value a, sky_value b, const char *file, int line, int col) {
    if (a.tag == SKY_INT && b.tag == SKY_INT) {
        if (b.as.i == 0) sky_trap("modulo by zero", file, line, col);
        if (a.as.i == (-9223372036854775807LL - 1) && b.as.i == -1) return sky_int(0);
        return sky_int(a.as.i % b.as.i);
    }
    if (a.tag == SKY_FLOAT && b.tag == SKY_FLOAT) {
        if (b.as.f == 0.0) sky_trap("modulo by zero", file, line, col);
        double q = a.as.f / b.as.f;
        if (!sky_is_finite(q)) sky_trap("float result is not finite", file, line, col);
        double t;
        if (q >= 9223372036854775807.0 || q <= -9223372036854775807.0) t = q;
        else t = (double)(int64_t)q;
        double r = a.as.f - t * b.as.f;
        if (!sky_is_finite(r)) sky_trap("float result is not finite", file, line, col);
        return sky_float(r);
    }
    sky_trap_apply("%", a, b, file, line, col);
    return sky_unit();
}
sky_value sky_neg(sky_value a, const char *file, int line, int col) {
    if (a.tag == SKY_INT) {
        if (a.as.i == (-9223372036854775807LL - 1)) sky_trap("integer overflow", file, line, col);
        return sky_int((int64_t)(0 - (uint64_t)a.as.i));
    }
    if (a.tag == SKY_FLOAT) return sky_float(-a.as.f);
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, "unary '-' expects int or float, got ");
    sky_buf_puts(&bf, sky_type_name(a.tag));
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, file, line, col);
    return sky_unit();
}
bool sky_require_bool(sky_value a, const char *what, const char *file, int line, int col) {
    if (a.tag != SKY_BOOL) {
        sky_buf bf; sky_buf_init(&bf);
        sky_buf_puts(&bf, what);
        sky_buf_puts(&bf, " expects bool, got ");
        sky_buf_puts(&bf, sky_type_name(a.tag));
        sky_buf_putc(&bf, '\0');
        sky_trap(bf.buf, file, line, col);
    }
    return a.as.b;
}
int64_t sky_as_int(sky_value a, const char *msg, const char *file, int line, int col) {
    if (a.tag != SKY_INT) sky_trap(msg, file, line, col);
    return a.as.i;
}
/* Ordering: `op` is "<", "<=", ">" or ">=". Mismatched or
 * non-orderable types fault, as the interpreter's _compare. */
bool sky_cmp(const char *op, sky_value a, sky_value b, const char *file, int line, int col) {
    if (a.tag != b.tag) sky_trap_compare(a, b, file, line, col);
    if (a.tag == SKY_INT) {
        if (op[0] == '<') return op[1] == '=' ? a.as.i <= b.as.i : a.as.i < b.as.i;
        return op[1] == '=' ? a.as.i >= b.as.i : a.as.i > b.as.i;
    }
    if (a.tag == SKY_FLOAT) {
        if (op[0] == '<') return op[1] == '=' ? a.as.f <= b.as.f : a.as.f < b.as.f;
        return op[1] == '=' ? a.as.f >= b.as.f : a.as.f > b.as.f;
    }
    if (a.tag == SKY_STR) {
        int c = sky_str_cmp(a.as.s, b.as.s);
        if (op[0] == '<') return op[1] == '=' ? c <= 0 : c < 0;
        return op[1] == '=' ? c >= 0 : c > 0;
    }
    sky_trap_compare(a, b, file, line, col);
    return false;
}
sky_value sky_err_value(sky_value v, const char *file, int line, int col) {
    if (v.tag != SKY_STR) {
        sky_buf bf; sky_buf_init(&bf);
        sky_buf_puts(&bf, "Err() expects a str, got ");
        sky_buf_puts(&bf, sky_type_name(v.tag));
        sky_buf_putc(&bf, '\0');
        sky_trap(bf.buf, file, line, col);
        return sky_unit();
    }
    return sky_result_value(false, v);
}
sky_value sky_try_payload(sky_value v, const char *file, int line, int col) {
    if (v.tag != SKY_RESULT) {
        sky_buf bf; sky_buf_init(&bf);
        sky_buf_puts(&bf, "'?' expects a result, got ");
        sky_buf_puts(&bf, sky_type_name(v.tag));
        sky_buf_putc(&bf, '\0');
        sky_trap(bf.buf, file, line, col);
        return sky_unit();
    }
    return v;
}

sky_value sky_call(sky_value callee, sky_value *args, int64_t nargs, const char *file, int line, int col) {
    if (callee.tag != SKY_FN) {
        sky_buf bf; sky_buf_init(&bf);
        sky_buf_puts(&bf, "cannot call ");
        sky_buf_puts(&bf, sky_type_name(callee.tag));
        sky_buf_putc(&bf, '\0');
        sky_trap(bf.buf, file, line, col);
        return sky_unit();
    }
    sky_closure *c = callee.as.closure;
    if (c->arity >= 0 && nargs != c->arity) {
        sky_buf bf; sky_buf_init(&bf);
        sky_buf_puts(&bf, c->name != (const char *)0 ? c->name : "function");
        sky_buf_puts(&bf, " expected ");
        sky_buf_puti(&bf, c->arity);
        sky_buf_puts(&bf, c->arity == 1 ? " argument, got " : " arguments, got ");
        sky_buf_puti(&bf, nargs);
        sky_buf_putc(&bf, '\0');
        sky_trap(bf.buf, file, line, col);
        return sky_unit();
    }
    if (sky_call_depth >= SKY_MAX_CALL_DEPTH) sky_trap_recursion();
    sky_call_file = file; sky_call_line = line; sky_call_col = col;
    sky_call_depth++;
    sky_value out = c->fn(c->env, args, nargs);
    sky_call_depth--;
    return out;
}
sky_value sky_module_get(sky_value mod, const char *name, const char *file, int line, int col) {
    if (mod.tag != SKY_MODULE) {
        sky_buf bf; sky_buf_init(&bf);
        sky_buf_puts(&bf, "member access expects a module, got ");
        sky_buf_puts(&bf, sky_type_name(mod.tag));
        sky_buf_putc(&bf, '\0');
        sky_trap(bf.buf, file, line, col);
        return sky_unit();
    }
    sky_module *m = mod.as.module;
    for (int64_t i = 0; i < m->count; i++) {
        if (!sky_cstr_eq(m->members[i].name, name)) continue;
        sky_member *mem = &m->members[i];
        if (mem->slot != (sky_value *)0) {
            if (!*mem->init) {
                sky_trap_undefined(name, file, line, col);
                return sky_unit();
            }
            return *mem->slot;
        }
        if (mem->closure != (sky_closure *)0) return sky_fn_value(mem->closure);
        if (mem->module != (sky_module *)0) return sky_module_value(mem->module);
        return sky_unit();
    }
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, "module '");
    sky_buf_puts(&bf, m->name);
    sky_buf_puts(&bf, "' has no binding '");
    sky_buf_puts(&bf, name);
    sky_buf_puts(&bf, "'");
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, file, line, col);
    return sky_unit();
}
sky_value sky_cell_read(sky_cell *cell, const char *name, const char *file, int line, int col) {
    if (!cell->init) {
        sky_trap_undefined(name, file, line, col);
        return sky_unit();
    }
    return cell->value;
}
void sky_check_init(bool init, const char *name, const char *file, int line, int col) {
    if (!init) sky_trap_undefined(name, file, line, col);
}

void sky_range_check(int64_t start, int64_t stop, const char *file, int line, int col) {
    if (stop > start) {
        uint64_t count = (uint64_t)stop - (uint64_t)start;
        if (count > 1000000) sky_trap("range exceeds 1000000 elements", file, line, col);
    }
}
sky_list *sky_range_list(int64_t start, int64_t stop, const char *file, int line, int col) {
    sky_range_check(start, stop, file, line, col);
    sky_list *out = sky_list_new(stop > start ? stop - start : 0);
    for (int64_t i = start; i < stop; i++) sky_list_push(out, sky_int(i));
    return out;
}
/* Snapshot the iterable, as the interpreter's _iterate: a list copy,
 * a string's characters, or a map's keys. */
sky_list *sky_iter_snapshot(sky_value v, const char *file, int line, int col) {
    if (v.tag == SKY_LIST) {
        sky_list *out = sky_list_new(v.as.list->len);
        for (int64_t i = 0; i < v.as.list->len; i++) sky_list_push(out, v.as.list->items[i]);
        return out;
    }
    if (v.tag == SKY_STR) {
        sky_list *out = sky_list_new(sky_str_codepoints(v.as.s));
        int64_t i = 0;
        while (i < v.as.s.len) {
            int64_t step = sky_utf8_step(v.as.s.data, v.as.s.len, i);
            char *buf = (char *)sky_alloc(step + 1);
            for (int64_t j = 0; j < step; j++) buf[j] = v.as.s.data[i + j];
            buf[step] = '\0';
            sky_list_push(out, sky_str_value(buf, step));
            i += step;
        }
        return out;
    }
    if (v.tag == SKY_MAP) {
        sky_list *out = sky_list_new(v.as.map->len);
        for (int64_t i = 0; i < v.as.map->len; i++) sky_list_push(out, v.as.map->keys[i]);
        return out;
    }
    sky_buf bf; sky_buf_init(&bf);
    sky_buf_puts(&bf, "for-in expects a list, string, or map, got ");
    sky_buf_puts(&bf, sky_type_name(v.tag));
    sky_buf_putc(&bf, '\0');
    sky_trap(bf.buf, file, line, col);
    return sky_list_new(0);
}

/* int(): "[+-]?[0-9]+", with an overflow trap. */
int64_t sky_parse_int(sky_str s) {
    int64_t i = 0;
    bool neg = false;
    if (i < s.len && (s.data[i] == '+' || s.data[i] == '-')) { neg = s.data[i] == '-'; i++; }
    if (i >= s.len) sky_trap_invalid_number("invalid integer ", s);
    uint64_t limit = neg ? 9223372036854775808ULL : 9223372036854775807ULL;
    uint64_t u = 0;
    for (; i < s.len; i++) {
        char c = s.data[i];
        if (c < '0' || c > '9') sky_trap_invalid_number("invalid integer ", s);
        uint64_t d = (uint64_t)(c - '0');
        if (u > (limit - d) / 10) sky_trap("integer overflow", sky_call_file, sky_call_line, sky_call_col);
        u = u * 10 + d;
    }
    if (neg) {
        if (u == 9223372036854775808ULL) return (-9223372036854775807LL - 1);
        return -(int64_t)u;
    }
    return (int64_t)u;
}
/* float(): [+-]?(?:[0-9]+\.[0-9]+|[0-9]+)(?:[eE][+-]?[0-9]+)? */
bool sky_float_syntax_ok(sky_str s) {
    int64_t i = 0;
    int64_t n = s.len;
    if (i < n && (s.data[i] == '+' || s.data[i] == '-')) i++;
    int64_t digits = 0;
    while (i < n && s.data[i] >= '0' && s.data[i] <= '9') { i++; digits++; }
    if (digits == 0) return false;
    if (i < n && s.data[i] == '.') {
        i++;
        int64_t frac = 0;
        while (i < n && s.data[i] >= '0' && s.data[i] <= '9') { i++; frac++; }
        if (frac == 0) return false;
    }
    if (i < n && (s.data[i] == 'e' || s.data[i] == 'E')) {
        i++;
        if (i < n && (s.data[i] == '+' || s.data[i] == '-')) i++;
        int64_t expd = 0;
        while (i < n && s.data[i] >= '0' && s.data[i] <= '9') { i++; expd++; }
        if (expd == 0) return false;
    }
    return i == n;
}

/* Builtins: each is a sky_cfn with arity -1 (checked here, with the
 * interpreter's messages). Faults report at the call site via the
 * sky_call_* globals. */
sky_value sky_bi_print(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    for (int64_t i = 0; i < nargs; i++) {
        if (i > 0) sky_print_space();
        sky_print_value(args[i]);
    }
    sky_print_newline();
    return sky_unit();
}
sky_value sky_bi_str(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("str", nargs, 1);
    sky_str s = sky_display_string(args[0]);
    return sky_str_value(s.data, s.len);
}
sky_value sky_bi_int(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("int", nargs, 1);
    sky_value v = args[0];
    if (v.tag == SKY_INT) return v;
    if (v.tag == SKY_FLOAT) {
        if (!sky_is_finite(v.as.f)) sky_trap("int() argument must be finite", sky_call_file, sky_call_line, sky_call_col);
        if (v.as.f >= 9223372036854775807.0 || v.as.f < -9223372036854775808.0) sky_trap("integer overflow", sky_call_file, sky_call_line, sky_call_col);
        return sky_int((int64_t)v.as.f);
    }
    if (v.tag == SKY_STR) return sky_int(sky_parse_int(v.as.s));
    sky_bi_convert_trap(v, "int");
    return sky_unit();
}
sky_value sky_bi_float(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("float", nargs, 1);
    sky_value v = args[0];
    if (v.tag == SKY_FLOAT) {
        if (!sky_is_finite(v.as.f)) sky_trap("float() argument must be finite", sky_call_file, sky_call_line, sky_call_col);
        return v;
    }
    if (v.tag == SKY_INT) return sky_float((double)v.as.i);
    if (v.tag == SKY_STR) {
        if (!sky_float_syntax_ok(v.as.s)) sky_trap_invalid_number("invalid float ", v.as.s);
        double out = 0.0;
        if (!sky_parse_f64(v.as.s.data, v.as.s.len, &out)) sky_trap_invalid_number("invalid float ", v.as.s);
        return sky_float(out);
    }
    sky_bi_convert_trap(v, "float");
    return sky_unit();
}
sky_value sky_bi_len(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("len", nargs, 1);
    sky_value v = args[0];
    if (v.tag == SKY_STR) return sky_int(sky_str_codepoints(v.as.s));
    if (v.tag == SKY_LIST) return sky_int(v.as.list->len);
    if (v.tag == SKY_MAP) return sky_int(v.as.map->len);
    sky_bi_type_trap("len() expects str, list, or map, got ", v);
    return sky_unit();
}
sky_value sky_bi_push(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("push", nargs, 2);
    if (args[0].tag != SKY_LIST) sky_bi_type_trap("push() expects a list, got ", args[0]);
    sky_list_push(args[0].as.list, args[1]);
    return sky_unit();
}
sky_value sky_bi_pop(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("pop", nargs, 1);
    if (args[0].tag != SKY_LIST) sky_bi_type_trap("pop() expects a list, got ", args[0]);
    sky_list *l = args[0].as.list;
    if (l->len == 0) sky_trap("pop from empty list", sky_call_file, sky_call_line, sky_call_col);
    l->len--;
    return l->items[l->len];
}
sky_value sky_bi_keys(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("keys", nargs, 1);
    if (args[0].tag != SKY_MAP) sky_bi_type_trap("keys() expects a map, got ", args[0]);
    sky_list *out = sky_list_new(args[0].as.map->len);
    for (int64_t i = 0; i < args[0].as.map->len; i++) sky_list_push(out, args[0].as.map->keys[i]);
    return sky_list_value(out);
}
sky_value sky_bi_has(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("has", nargs, 2);
    if (args[0].tag != SKY_MAP) sky_bi_type_trap("has() expects a map, got ", args[0]);
    if (args[1].tag != SKY_INT && args[1].tag != SKY_BOOL && args[1].tag != SKY_STR) {
        sky_trap("map key must be int, bool, or str", sky_call_file, sky_call_line, sky_call_col);
    }
    return sky_bool(sky_map_find(args[0].as.map, args[1]) >= 0);
}
sky_value sky_bi_get(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("get", nargs, 2);
    if (args[0].tag != SKY_MAP) sky_bi_type_trap("get() expects a map, got ", args[0]);
    if (args[1].tag != SKY_INT && args[1].tag != SKY_BOOL && args[1].tag != SKY_STR) {
        sky_trap("map key must be int, bool, or str", sky_call_file, sky_call_line, sky_call_col);
    }
    int64_t i = sky_map_find(args[0].as.map, args[1]);
    if (i < 0) {
        sky_str s = sky_missing_key_str(args[1]);
        return sky_result_value(false, sky_str_value(s.data, s.len));
    }
    return sky_result_value(true, args[0].as.map->values[i]);
}
sky_value sky_bi_range(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity_range("range", nargs, 1, 2);
    int64_t start = 0;
    int64_t stop = 0;
    if (nargs == 1) {
        if (args[0].tag != SKY_INT) sky_trap("range() arguments must be int", sky_call_file, sky_call_line, sky_call_col);
        stop = args[0].as.i;
    } else {
        if (args[0].tag != SKY_INT || args[1].tag != SKY_INT) sky_trap("range() arguments must be int", sky_call_file, sky_call_line, sky_call_col);
        start = args[0].as.i; stop = args[1].as.i;
    }
    return sky_list_value(sky_range_list(start, stop, sky_call_file, sky_call_line, sky_call_col));
}
sky_value sky_bi_typeof(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("typeof", nargs, 1);
    const char *name = sky_type_name(args[0].tag);
    return sky_str_value(name, sky_cstr_len(name));
}
sky_value sky_bi_is_ok(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("is_ok", nargs, 1);
    if (args[0].tag != SKY_RESULT) sky_bi_type_trap("is_ok() expects a result, got ", args[0]);
    return sky_bool(args[0].as.result->ok);
}
sky_value sky_bi_is_err(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("is_err", nargs, 1);
    if (args[0].tag != SKY_RESULT) sky_bi_type_trap("is_err() expects a result, got ", args[0]);
    return sky_bool(!args[0].as.result->ok);
}
sky_value sky_bi_unwrap(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("unwrap", nargs, 1);
    if (args[0].tag != SKY_RESULT) sky_bi_type_trap("unwrap() expects a result, got ", args[0]);
    if (!args[0].as.result->ok) sky_trap_of("unwrap of ", args[0]);
    return args[0].as.result->value;
}
sky_value sky_bi_unwrap_err(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("unwrap_err", nargs, 1);
    if (args[0].tag != SKY_RESULT) sky_bi_type_trap("unwrap_err() expects a result, got ", args[0]);
    if (args[0].as.result->ok) sky_trap_of("unwrap_err of ", args[0]);
    return args[0].as.result->value;
}
sky_value sky_bi_assert(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity_range("assert", nargs, 1, 2);
    if (args[0].tag != SKY_BOOL) sky_bi_type_trap("assert condition must be bool, got ", args[0]);
    if (args[0].as.b) return sky_unit();
    if (nargs == 2) {
        if (args[1].tag != SKY_STR) sky_bi_type_trap("assert message must be str, got ", args[1]);
        sky_buf bf; sky_buf_init(&bf);
        sky_buf_putn(&bf, args[1].as.s.data, args[1].as.s.len);
        sky_buf_putc(&bf, '\0');
        sky_trap(bf.buf, sky_call_file, sky_call_line, sky_call_col);
    }
    sky_trap("assertion failed", sky_call_file, sky_call_line, sky_call_col);
    return sky_unit();
}
"""

_RUNTIME += _RUNTIME2


@dataclass(slots=True)
class _EmitBinding:
    """How a Skynet name is stored in the emitted C."""

    c_name: str  # C identifier/expression: local var, cell pointer, global
    is_cell: bool  # c_name is a sky_cell* (read via sky_cell_read)
    is_top: bool  # a top-level global (init check inside functions)
    init_flag: str | None  # the init flag variable, for top-level bindings
    name: str  # the Skynet name (for trap messages)


@dataclass(slots=True)
class _FnCtx:
    node: Node  # the FnExpr/FnStmt node, or the Program for the top level
    defined: set[str]  # names defined in this function
    captured: set[str]  # names this function captures from enclosing fns


class _ClosureAnalysis:
    """Which variables each function captures, and which need cells.

    A variable needs a cell in its defining function when a nested
    function captures it. Top-level names are globals (never cells);
    builtins and module aliases are values, not variables. The
    `defined` set is per-function, not per-block: a name defined in
    any block of a function counts as defined in it, which can only
    over-approximate (a cell where a plain local would do).
    """

    def __init__(self, global_names: set[str]) -> None:
        self.global_names = global_names
        self.captures: dict[int, set[str]] = {}
        self.cells: dict[int, set[str]] = {}
        self._stack: list[_FnCtx] = []

    def run(self, program: Program) -> None:
        self._stack.append(_FnCtx(program, set(), set()))
        for stmt in program.statements:
            if isinstance(stmt, FnStmt):
                self._fn(stmt, stmt.params, stmt.body)
            elif isinstance(stmt, Let):
                # A top-level let is a global; only its initializer
                # is walked (closures in it may capture block locals).
                self._expr(stmt.expr)
            elif isinstance(stmt, Import):
                pass
            else:
                self._stmt(stmt)
        self._stack.pop()

    def _reference(self, name: str) -> None:
        for i in range(len(self._stack) - 1, -1, -1):
            ctx = self._stack[i]
            if name in ctx.defined:
                if i == len(self._stack) - 1:
                    return  # defined in the current fn: a local
                cur = self._stack[-1]
                cur.captured.add(name)
                self.cells.setdefault(id(ctx.node), set()).add(name)
                return
        # A global (top-level, builtin, module alias) or undefined
        # (the checker rejects those before emission).

    def _fn(self, node: Node, params: list[str], body: Block) -> None:
        ctx = _FnCtx(node, set(params), set())
        self._stack.append(ctx)
        self._block(body)
        self._stack.pop()
        self.captures[id(node)] = set(ctx.captured)
        # Transitive forwarding: a name this fn captured that is not
        # defined in the enclosing fn must be captured by it too, so
        # it can be passed down.
        if self._stack:
            parent = self._stack[-1]
            for name in ctx.captured:
                if name not in parent.defined and name not in self.global_names:
                    parent.captured.add(name)

    def _block(self, block: Block) -> None:
        for stmt in block.statements:
            self._stmt(stmt)

    def _stmt(self, stmt: Node) -> None:
        if isinstance(stmt, ExprStmt):
            self._expr(stmt.expr)
        elif isinstance(stmt, Let):
            # The name is in scope for closures in its own initializer
            # (self-reference); direct reads are rejected by the checker.
            self._stack[-1].defined.add(stmt.name)
            self._expr(stmt.expr)
        elif isinstance(stmt, FnStmt):
            self._stack[-1].defined.add(stmt.name)
            self._fn(stmt, stmt.params, stmt.body)
        elif isinstance(stmt, Assign):
            self._place(stmt.target)
            self._expr(stmt.expr)
        elif isinstance(stmt, Return):
            if stmt.expr is not None:
                self._expr(stmt.expr)
        elif isinstance(stmt, If):
            self._expr(stmt.cond)
            self._block(stmt.then_branch)
            if isinstance(stmt.else_branch, If):
                self._stmt(stmt.else_branch)
            elif isinstance(stmt.else_branch, Block):
                self._block(stmt.else_branch)
        elif isinstance(stmt, While):
            self._expr(stmt.cond)
            self._block(stmt.body)
        elif isinstance(stmt, For):
            self._expr(stmt.iterable)
            self._stack[-1].defined.add(stmt.name)
            self._block(stmt.body)
        elif isinstance(stmt, Block):
            self._block(stmt)
        elif isinstance(stmt, (Break, Continue, Import)):
            pass

    def _place(self, node: Node) -> None:
        if isinstance(node, Name):
            self._reference(node.name)
        elif isinstance(node, Index):
            self._place(node.object)
            self._expr(node.index)
        elif isinstance(node, Member):
            self._expr(node.object)

    def _expr(self, node: Node) -> None:
        if isinstance(node, Name):
            self._reference(node.name)
        elif isinstance(node, (IntLit, FloatLit, StrLit, BoolLit, UnitLit)):
            pass
        elif isinstance(node, ListLit):
            for el in node.elements:
                self._expr(el)
        elif isinstance(node, MapLit):
            for key, value in node.entries:
                self._expr(key)
                self._expr(value)
        elif isinstance(node, FnExpr):
            self._fn(node, node.params, node.body)
        elif isinstance(node, (OkLit, ErrLit, TryOp)):
            self._expr(node.expr)
        elif isinstance(node, Unary):
            self._expr(node.expr)
        elif isinstance(node, Binary):
            self._expr(node.left)
            self._expr(node.right)
        elif isinstance(node, Call):
            self._expr(node.callee)
            for arg in node.args:
                self._expr(arg)
        elif isinstance(node, Index):
            self._expr(node.object)
            self._expr(node.index)
        elif isinstance(node, Member):
            self._expr(node.object)


# Native `fs` module (job #2552, first slice). Emitted only when a file
# imports "fs". The arity/type traps match the interpreter's messages.
_NATIVE_FS_C = r"""/* Native stdlib module fs: members call host hooks (see module docstring).
 * Before any hook runs, the runtime refuses credential-like basenames with
 * the interpreter's message (same rules as stdlib_fs._is_secret_name). */
extern int sky_vfs_exists(const char *path, int64_t len, const char **err, int64_t *err_len);
extern int sky_vfs_read_text(const char *path, int64_t len, const char **out, int64_t *out_len, const char **err, int64_t *err_len);
extern int sky_vfs_write_text(const char *path, int64_t len, const char *data, int64_t data_len, const char **err, int64_t *err_len);
static int64_t sky_nat_fs_strlen(const char *s) { int64_t n = 0; while (s[n]) n++; return n; }
static char sky_nat_fs_lower(char c) { return (c >= 'A' && c <= 'Z') ? (char)(c - 'A' + 'a') : c; }
static bool sky_nat_fs_eq(const char *a, int64_t n, const char *lit) {
    int64_t i = 0;
    for (; i < n && lit[i]; i++) if (sky_nat_fs_lower(a[i]) != lit[i]) return false;
    return i == n && lit[i] == 0;
}
static bool sky_nat_fs_secret(const char *p, int64_t n) {
    static const char *const exact[] = {".env", ".env.local", ".env.production", "id_rsa", "id_dsa",
        "id_ecdsa", "id_ed25519", "authorized_keys", "known_hosts"};
    static const char *const suffixes[] = {".pem", ".key", ".p12", ".pfx"};
    static const char *const parts[] = {"secret", "credential", "apikey", "api_key"};
    while (n > 1 && p[n - 1] == '/') n--;
    int64_t s = n;
    while (s > 0 && p[s - 1] != '/') s--;
    const char *b = p + s;
    int64_t bn = n - s;
    for (size_t i = 0; i < sizeof exact / sizeof exact[0]; i++) if (sky_nat_fs_eq(b, bn, exact[i])) return true;
    for (size_t i = 0; i < sizeof suffixes / sizeof suffixes[0]; i++) {
        int64_t m = sky_nat_fs_strlen(suffixes[i]);
        if (m <= bn && sky_nat_fs_eq(b + bn - m, m, suffixes[i])) return true;
    }
    if (bn >= 5 && sky_nat_fs_eq(b, 5, ".env.")) return true;
    for (size_t i = 0; i < sizeof parts / sizeof parts[0]; i++) {
        int64_t m = sky_nat_fs_strlen(parts[i]);
        for (int64_t k = 0; k + m <= bn; k++) if (sky_nat_fs_eq(b + k, m, parts[i])) return true;
    }
    return false;
}
static sky_value sky_nat_fs_err(const char *err, int64_t err_len) {
    if (!err) { err = "error"; err_len = 5; }
    return sky_result_value(false, sky_str_value(err, err_len));
}
static sky_value sky_nat_fs_refused(void) {
    static const char msg[] = "refused: secret or credential path";
    return sky_nat_fs_err(msg, (int64_t)sizeof msg - 1);
}
sky_value sky_nat_fs_exists(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("exists", nargs, 1);
    if (args[0].tag != SKY_STR) sky_bi_type_trap("exists() expected str, got ", args[0]);
    if (sky_nat_fs_secret(args[0].as.s.data, args[0].as.s.len)) return sky_nat_fs_refused();
    const char *err = (const char *)0;
    int64_t err_len = 0;
    int r = sky_vfs_exists(args[0].as.s.data, args[0].as.s.len, &err, &err_len);
    if (r < 0) return sky_nat_fs_err(err, err_len);
    return sky_result_value(true, sky_bool(r != 0));
}
sky_value sky_nat_fs_read_text(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("read_text", nargs, 1);
    if (args[0].tag != SKY_STR) sky_bi_type_trap("read_text() expected str, got ", args[0]);
    if (sky_nat_fs_secret(args[0].as.s.data, args[0].as.s.len)) return sky_nat_fs_refused();
    const char *out = (const char *)0;
    int64_t out_len = 0;
    const char *err = (const char *)0;
    int64_t err_len = 0;
    int r = sky_vfs_read_text(args[0].as.s.data, args[0].as.s.len, &out, &out_len, &err, &err_len);
    if (r < 0) return sky_nat_fs_err(err, err_len);
    if (!out || out_len < 0) out_len = 0;
    char *copy = (char *)sky_alloc(out_len + 1);
    for (int64_t i = 0; i < out_len; i++) copy[i] = out[i];
    copy[out_len] = 0;
    return sky_result_value(true, sky_str_value(copy, out_len));
}
sky_value sky_nat_fs_write_text(void *env, sky_value *args, int64_t nargs) {
    (void)env;
    sky_bi_arity("write_text", nargs, 2);
    if (args[0].tag != SKY_STR) sky_bi_type_trap("write_text() path must be str, got ", args[0]);
    if (args[1].tag != SKY_STR) sky_bi_type_trap("write_text() content must be str, got ", args[1]);
    if (sky_nat_fs_secret(args[0].as.s.data, args[0].as.s.len)) return sky_nat_fs_refused();
    const char *err = (const char *)0;
    int64_t err_len = 0;
    int r = sky_vfs_write_text(args[0].as.s.data, args[0].as.s.len, args[1].as.s.data, args[1].as.s.len, &err, &err_len);
    if (r < 0) return sky_nat_fs_err(err, err_len);
    return sky_result_value(true, sky_unit());
}
sky_closure sky_cl_nat_fs_exists = {sky_nat_fs_exists, (void *)0, -1, "exists"};
sky_closure sky_cl_nat_fs_read_text = {sky_nat_fs_read_text, (void *)0, -1, "read_text"};
sky_closure sky_cl_nat_fs_write_text = {sky_nat_fs_write_text, (void *)0, -1, "write_text"};
sky_member sky_nat_fs_members[] = {
    {"exists", (sky_value *)0, (bool *)0, &sky_cl_nat_fs_exists, (sky_module *)0},
    {"read_text", (sky_value *)0, (bool *)0, &sky_cl_nat_fs_read_text, (sky_module *)0},
    {"write_text", (sky_value *)0, (bool *)0, &sky_cl_nat_fs_write_text, (sky_module *)0},
};
sky_module sky_nat_fs_mod = {"fs", sky_nat_fs_members, 3};
""".splitlines()


class _CodeGenerator(TypeChecker):
    """Lowers a checked program to freestanding C11.

    Emission is in ANF: `_emit_expr` appends sequenced statements to
    the output and returns a C expression for the value. That pins the
    interpreter's evaluation order (callee, then arguments
    left-to-right), which C's unspecified argument order would not.
    """

    def __init__(
        self,
        program: Program,
        filename: str,
        base_dir: str | Path | None = None,
    ) -> None:
        super().__init__(program, filename, collect=False, base_dir=base_dir)
        self._infer()
        # Modules in dependency-first order: the cache is filled
        # depth-first, so insertion order is a valid init order.
        self._modules: list[_ModuleInfo] = list(self._module_cache.values())
        self._module_index: dict[Path, int] = {
            info.path: i for i, info in enumerate(self._modules)
        }
        self._temp_n = 0
        self._local_n = 0
        self._closure_n = 0
        self._fn_decls: list[str] = []
        self._fn_defs: list[str] = []
        self._env_structs: list[str] = []
        self._scopes: list[dict[str, _EmitBinding]] = []
        self._in_fn = False
        self._cur_fn_id: int | None = None
        self._cur_checker: TypeChecker = self
        self._cur_prefix = ""
        self._analysis: _ClosureAnalysis | None = None

    # ---------- assembly ----------

    def generate(self) -> str:
        # Emit all functions first (closures are numbered as encountered).
        for i, info in enumerate(self._modules):
            assert info.checker is not None
            self._set_file(info.checker, f"m{i}_")
            for name in info.checker.fn_order:
                self._emit_named_fn(name)
        self._set_file(self, "")
        for name in self.fn_order:
            self._emit_named_fn(name)
        # Module inits, then the main entry point.
        init_defs: list[str] = []
        for i, info in enumerate(self._modules):
            assert info.checker is not None
            self._set_file(info.checker, f"m{i}_")
            init_defs.append(self._emit_init(i, info.checker))
        self._set_file(self, "")
        main_def = self._emit_main()

        out: list[str] = [
            "/* Generated by the Skynet C backend (lang/skynet/skynet/codegen.py).",
            " * Freestanding C11: only <stdint.h>, <stddef.h>, <stdbool.h>. No libc.",
            " * Runtime hooks (provided by the host): sky_print_i64, sky_print_f64,",
            " * sky_print_str, sky_print_bool, sky_print_space, sky_print_newline,",
            " * sky_trap, sky_format_f64, sky_parse_f64"
            + (", sky_vfs_exists, sky_vfs_read_text, sky_vfs_write_text (fs imported)." if self._uses_native("fs") else "."),
            " * Entry point: void sky_main(void). */",
            _RUNTIME,
        ]
        if self._fn_decls:
            out.append("")
            out.extend(self._fn_decls)
        if self._env_structs:
            out.append("")
            out.extend(self._env_structs)
        out.append("")
        out.append("/* Builtin singletons: one closure value per builtin. */")
        for name in sorted(_BUILTINS):
            out.append(
                f'sky_closure sky_cl_bi_{name} = {{sky_bi_{name}, (void *)0, -1, "{name}"}};'
            )
        if self._uses_native("fs"):
            out.append("")
            out.extend(_NATIVE_FS_C)
        out.append("")
        out.append("/* Top-level bindings (main file). */")
        for let in self.top_lets:
            out.append(f"sky_value sky_g_{let.name};")
            out.append(f"bool sky_g_init_{let.name};")
        for name in self.fn_order:
            stmt = self.fns[name]
            out.append(
                f'sky_closure sky_cl_{name} = {{sky_fn_{name}, (void *)0, {len(stmt.params)}, "{name}"}};'
            )
        for i, info in enumerate(self._modules):
            checker = info.checker
            assert checker is not None
            out.append("")
            out.append(f"/* Module {i}: {info.source_name}. */")
            for let in checker.top_lets:
                out.append(f"sky_value sky_m{i}_g_{let.name};")
                out.append(f"bool sky_m{i}_g_init_{let.name};")
            for name in checker.fn_order:
                stmt = checker.fns[name]
                out.append(
                    f"sky_closure sky_m{i}_cl_{name} = {{sky_m{i}_fn_{name}, (void *)0, {len(stmt.params)}, \"{name}\"}};"
                )
            members: list[str] = []
            for let in checker.top_lets:
                members.append(
                    f'{{"{let.name}", &sky_m{i}_g_{let.name}, &sky_m{i}_g_init_{let.name}, (sky_closure *)0, (sky_module *)0}}'
                )
            for name in checker.fn_order:
                members.append(
                    f'{{"{name}", (sky_value *)0, (bool *)0, &sky_m{i}_cl_{name}, (sky_module *)0}}'
                )
            for alias, sub in checker.module_aliases.items():
                j = self._module_index[sub.path]
                members.append(
                    f'{{"{alias}", (sky_value *)0, (bool *)0, (sky_closure *)0, &sky_m{j}_mod}}'
                )
            stem = Path(info.path).stem
            if not members:
                # An empty initializer list is not standard C; emit a
                # dummy entry that is never reached (count is 0).
                members.append(
                    '{"", (sky_value *)0, (bool *)0, (sky_closure *)0, (sky_module *)0}'
                )
                count = 0
            else:
                count = len(members)
            out.append(f"sky_member sky_m{i}_members[] = {{{', '.join(members)}}};")
            out.append(
                f'sky_module sky_m{i}_mod = {{"{stem}", sky_m{i}_members, {count}}};'
            )
        out.append("")
        out.extend(self._fn_defs)
        out.extend(init_defs)
        out.append(main_def)
        return "\n".join(out) + "\n"

    # ---------- file context ----------

    def _uses_native(self, module: str) -> bool:
        checkers = [self] + [m.checker for m in self._modules if m.checker is not None]
        return any(module in c.native_aliases.values() for c in checkers)

    def _set_file(self, checker: TypeChecker, prefix: str) -> None:
        self._cur_checker = checker
        self._cur_prefix = prefix
        global_names = (
            set(checker.top_types)
            | set(checker.fns)
            | set(checker.module_aliases)
            | set(checker.native_aliases)
            | set(_BUILTINS)
        )
        analysis = _ClosureAnalysis(global_names)
        analysis.run(checker.program)
        self._analysis = analysis

    def _fresh_temp(self) -> str:
        self._temp_n += 1
        return f"sky_t{self._temp_n}"

    def _fresh_local(self) -> int:
        self._local_n += 1
        return self._local_n

    def _loc(self, node: Node) -> str:
        return (
            f"{_c_str(self._cur_checker.filename)}, {node.line}, {node.column}"
        )

    def _top_frame(self) -> dict[str, _EmitBinding]:
        frame: dict[str, _EmitBinding] = {}
        for name in self._cur_checker.top_types:
            frame[name] = _EmitBinding(
                f"sky_{self._cur_prefix}g_{name}",
                False,
                True,
                f"sky_{self._cur_prefix}g_init_{name}",
                name,
            )
        return frame

    def _lookup_emit(self, name: str) -> _EmitBinding | None:
        for frame in reversed(self._scopes):
            if name in frame:
                return frame[name]
        return None

    def _needs_cell(self, name: str) -> bool:
        assert self._analysis is not None
        assert self._cur_fn_id is not None
        return name in self._analysis.cells.get(self._cur_fn_id, set())

    # ---------- functions ----------

    def _emit_named_fn(self, name: str) -> None:
        stmt = self._cur_checker.fns[name]
        c_name = f"sky_{self._cur_prefix}fn_{name}"
        self._fn_decls.append(
            f"sky_value {c_name}(void *env, sky_value *args, int64_t nargs);"
        )
        lines = [f"sky_value {c_name}(void *env, sky_value *args, int64_t nargs) {{"]
        lines.append("    (void)env;")
        lines.append("    (void)nargs;")
        if not stmt.params:
            lines.append("    (void)args;")
        saved = (self._scopes, self._in_fn, self._cur_fn_id)
        self._scopes = [self._top_frame(), {}]
        self._in_fn = True
        self._cur_fn_id = id(stmt)
        self._emit_params(stmt.params, lines, 1)
        self._emit_block(stmt.body, lines, 1)
        lines.append("    return sky_unit();")
        lines.append("}")
        self._fn_defs.append("\n".join(lines))
        self._scopes, self._in_fn, self._cur_fn_id = saved

    def _emit_params(
        self, params: list[str], lines: list[str], indent: int
    ) -> None:
        pad = "    " * indent
        for i, param in enumerate(params):
            if self._needs_cell(param):
                c = f"sky_c_{param}_{self._fresh_local()}"
                lines.append(f"{pad}sky_cell *{c} = sky_alloc_cell();")
                lines.append(f"{pad}{c}->value = args[{i}];")
                lines.append(f"{pad}{c}->init = true;")
                self._scopes[-1][param] = _EmitBinding(c, True, False, None, param)
            else:
                v = f"sky_v_{param}_{self._fresh_local()}"
                lines.append(f"{pad}sky_value {v} = args[{i}];")
                # An unused parameter must not warn under -Wall -Wextra.
                lines.append(f"{pad}(void){v};")
                self._scopes[-1][param] = _EmitBinding(v, False, False, None, param)

    def _emit_closure_fn(
        self,
        params: list[str],
        body: Block,
        key_id: int,
        c_fn: str,
        env_type: str | None,
        captured: list[str],
    ) -> None:
        self._fn_decls.append(
            f"sky_value {c_fn}(void *env, sky_value *args, int64_t nargs);"
        )
        lines = [f"sky_value {c_fn}(void *env, sky_value *args, int64_t nargs) {{"]
        if not captured:
            lines.append("    (void)env;")
        lines.append("    (void)nargs;")
        if not params:
            lines.append("    (void)args;")
        saved = (self._scopes, self._in_fn, self._cur_fn_id)
        self._scopes = [self._top_frame(), {}]
        self._in_fn = True
        self._cur_fn_id = key_id
        if captured:
            assert env_type is not None
            lines.append(f"    {env_type} *sky_e = ({env_type} *)env;")
            for name in captured:
                self._scopes[-1][name] = _EmitBinding(
                    f"sky_e->{_c_name(name)}", True, False, None, name
                )
        self._emit_params(params, lines, 1)
        self._emit_block(body, lines, 1)
        lines.append("    return sky_unit();")
        lines.append("}")
        self._fn_defs.append("\n".join(lines))
        self._scopes, self._in_fn, self._cur_fn_id = saved

    def _emit_closure_value(
        self,
        params: list[str],
        body: Block,
        key_id: int,
        lines: list[str],
        indent: int,
    ) -> str:
        assert self._analysis is not None
        n = self._closure_n
        self._closure_n += 1
        c_fn = f"sky_fn_cl_{n}"
        captured = sorted(self._analysis.captures.get(key_id, set()))
        env_type = None
        if captured:
            env_type = f"sky_env_{n}"
            fields = "\n".join(
                f"    sky_cell *{_c_name(name)};" for name in captured
            )
            self._env_structs.append(f"typedef struct {{\n{fields}\n}} {env_type};")
        self._emit_closure_fn(params, body, key_id, c_fn, env_type, captured)
        pad = "    " * indent
        cl = self._fresh_temp()
        lines.append(
            f"{pad}sky_closure *{cl} = (sky_closure *)sky_alloc((int64_t)sizeof(sky_closure));"
        )
        lines.append(f"{pad}{cl}->fn = {c_fn};")
        if captured:
            assert env_type is not None
            env = self._fresh_temp()
            lines.append(
                f"{pad}{env_type} *{env} = ({env_type} *)sky_alloc((int64_t)sizeof({env_type}));"
            )
            for name in captured:
                binding = self._lookup_emit(name)
                assert binding is not None and binding.is_cell, name
                lines.append(f"{pad}{env}->{_c_name(name)} = {binding.c_name};")
            lines.append(f"{pad}{cl}->env = (void *){env};")
        else:
            lines.append(f"{pad}{cl}->env = (void *)0;")
        lines.append(f"{pad}{cl}->arity = {len(params)};")
        lines.append(f"{pad}{cl}->name = (const char *)0;")
        return f"sky_fn_value({cl})"

    # ---------- top level ----------

    def _emit_init(self, index: int, checker: TypeChecker) -> str:
        c_name = f"sky_m{index}_init"
        self._fn_decls.append(f"void {c_name}(void);")
        lines = [f"void {c_name}(void) {{"]
        saved = (self._scopes, self._in_fn, self._cur_fn_id)
        self._scopes = [self._top_frame()]
        self._in_fn = False
        self._cur_fn_id = id(checker.program)
        for stmt in checker.program.statements:
            if isinstance(stmt, (FnStmt, Import)):
                continue
            if isinstance(stmt, Let):
                self._emit_top_let(stmt, lines, 1)
            else:
                self._emit_stmt(stmt, lines, 1)
        lines.append("}")
        self._scopes, self._in_fn, self._cur_fn_id = saved
        return "\n".join(lines)

    def _emit_main(self) -> str:
        lines = ["void sky_main(void) {"]
        lines.append(f"    sky_main_file = {_c_str(self.filename)};")
        for i in range(len(self._modules)):
            lines.append(f"    sky_m{i}_init();")
        saved = (self._scopes, self._in_fn, self._cur_fn_id)
        self._scopes = [self._top_frame()]
        self._in_fn = False
        self._cur_fn_id = id(self.program)
        for stmt in self.program.statements:
            if isinstance(stmt, (FnStmt, Import)):
                continue
            if isinstance(stmt, Let):
                self._emit_top_let(stmt, lines, 1)
            else:
                self._emit_stmt(stmt, lines, 1)
        lines.append("}")
        self._scopes, self._in_fn, self._cur_fn_id = saved
        return "\n".join(lines)

    def _emit_top_let(self, stmt: Let, lines: list[str], indent: int) -> None:
        pad = "    " * indent
        g = f"sky_{self._cur_prefix}g_{stmt.name}"
        flag = f"sky_{self._cur_prefix}g_init_{stmt.name}"
        val = self._emit_expr(stmt.expr, lines, indent)
        lines.append(f"{pad}{g} = {val};")
        lines.append(f"{pad}{flag} = true;")

    # ---------- statements ----------

    def _emit_block(self, block: Block, lines: list[str], indent: int) -> None:
        pad = "    " * indent
        lines.append(f"{pad}{{")
        self._emit_block_contents(block, lines, indent + 1)
        lines.append(f"{pad}}}")

    def _emit_block_contents(
        self, block: Block, lines: list[str], indent: int
    ) -> None:
        self._scopes.append({})
        for stmt in block.statements:
            self._emit_stmt(stmt, lines, indent)
        self._scopes.pop()

    def _emit_local_binding(
        self, name: str, value_fn, lines: list[str], indent: int
    ) -> None:
        """Bind a local: a cell when a nested function captures it.

        The cell is allocated (and registered) before the initializer
        runs, so a closure in the initializer can capture the binding
        itself (`let f = fn() { f(); };`).
        """
        pad = "    " * indent
        if self._needs_cell(name):
            c = f"sky_c_{name}_{self._fresh_local()}"
            lines.append(f"{pad}sky_cell *{c} = sky_alloc_cell();")
            self._scopes[-1][name] = _EmitBinding(c, True, False, None, name)
            val = value_fn()
            lines.append(f"{pad}{c}->value = {val};")
            lines.append(f"{pad}{c}->init = true;")
        else:
            val = value_fn()
            v = f"sky_v_{name}_{self._fresh_local()}"
            lines.append(f"{pad}sky_value {v} = {val};")
            # An unused local must not warn under -Wall -Wextra.
            lines.append(f"{pad}(void){v};")
            self._scopes[-1][name] = _EmitBinding(v, False, False, None, name)

    def _emit_stmt(self, stmt: Node, lines: list[str], indent: int) -> None:
        pad = "    " * indent
        if isinstance(stmt, ExprStmt):
            expr = self._emit_expr(stmt.expr, lines, indent)
            lines.append(f"{pad}(void)({expr});")
        elif isinstance(stmt, Let):
            self._emit_local_binding(
                stmt.name,
                lambda: self._emit_expr(stmt.expr, lines, indent),
                lines,
                indent,
            )
        elif isinstance(stmt, FnStmt):
            # Nested function: a let holding a closure. The closure's
            # captures are keyed by the FnStmt's own id.
            self._emit_local_binding(
                stmt.name,
                lambda: self._emit_closure_value(
                    stmt.params, stmt.body, id(stmt), lines, indent
                ),
                lines,
                indent,
            )
        elif isinstance(stmt, Assign):
            if isinstance(stmt.target, Name):
                val = self._emit_expr(stmt.expr, lines, indent)
                binding = self._lookup_emit(stmt.target.name)
                assert binding is not None
                if binding.is_cell:
                    lines.append(f"{pad}{binding.c_name}->value = {val};")
                else:
                    lines.append(f"{pad}{binding.c_name} = {val};")
            elif isinstance(stmt.target, Index):
                container = self._emit_place(stmt.target.object, lines, indent)
                idx = self._emit_expr(stmt.target.index, lines, indent)
                val = self._emit_expr(stmt.expr, lines, indent)
                lines.append(
                    f"{pad}sky_index_set({container}, {idx}, {val}, {self._loc(stmt.target)});"
                )
            else:
                raise CodegenError(
                    "invalid assignment target",
                    stmt.line,
                    stmt.column,
                    self._cur_checker.filename,
                )
        elif isinstance(stmt, Return):
            if stmt.expr is not None:
                val = self._emit_expr(stmt.expr, lines, indent)
                lines.append(f"{pad}return {val};")
            else:
                lines.append(f"{pad}return sky_unit();")
        elif isinstance(stmt, If):
            cond = self._emit_expr(stmt.cond, lines, indent)
            lines.append(
                f"{pad}if (sky_require_bool({cond}, \"condition\", {self._loc(stmt.cond)})) {{"
            )
            self._emit_block_contents(stmt.then_branch, lines, indent + 1)
            if isinstance(stmt.else_branch, If):
                lines.append(f"{pad}}} else {{")
                self._emit_stmt(stmt.else_branch, lines, indent + 1)
                lines.append(f"{pad}}}")
            elif isinstance(stmt.else_branch, Block):
                lines.append(f"{pad}}} else {{")
                self._emit_block_contents(stmt.else_branch, lines, indent + 1)
                lines.append(f"{pad}}}")
            else:
                lines.append(f"{pad}}}")
        elif isinstance(stmt, While):
            lines.append(f"{pad}while (1) {{")
            cond = self._emit_expr(stmt.cond, lines, indent + 1)
            lines.append(
                f"{pad}    if (!sky_require_bool({cond}, \"condition\", {self._loc(stmt.cond)})) break;"
            )
            self._emit_block_contents(stmt.body, lines, indent + 1)
            lines.append(f"{pad}}}")
        elif isinstance(stmt, For):
            self._emit_for(stmt, lines, indent)
        elif isinstance(stmt, Break):
            lines.append(f"{pad}break;")
        elif isinstance(stmt, Continue):
            lines.append(f"{pad}continue;")
        elif isinstance(stmt, Block):
            self._emit_block(stmt, lines, indent)
        elif isinstance(stmt, Import):
            pass  # Module inits run from sky_main.
        else:
            raise CodegenError(
                f"unsupported statement {type(stmt).__name__}",
                stmt.line,
                stmt.column,
                self._cur_checker.filename,
            )

    def _is_range_call(self, node: Node) -> bool:
        """A `range(...)` call to the builtin (unshadowed)."""
        return (
            isinstance(node, Call)
            and isinstance(node.callee, Name)
            and node.callee.name == "range"
            and self._lookup_emit("range") is None
            and "range" not in self._cur_checker.fns
            and "range" not in self._cur_checker.module_aliases
        )

    def _emit_for(self, stmt: For, lines: list[str], indent: int) -> None:
        pad = "    " * indent
        n = self._fresh_local()
        lines.append(f"{pad}{{")
        if self._is_range_call(stmt.iterable):
            call = stmt.iterable
            assert isinstance(call, Call)
            loc = self._loc(call)
            if len(call.args) == 1:
                t_stop = self._emit_expr(call.args[0], lines, indent + 1)
                lines.append(
                    f"{pad}    int64_t sky_start_{n} = 0;"
                )
                lines.append(
                    f"{pad}    int64_t sky_stop_{n} = sky_as_int({t_stop}, \"range() arguments must be int\", {loc});"
                )
            else:
                t_start = self._emit_expr(call.args[0], lines, indent + 1)
                t_stop = self._emit_expr(call.args[1], lines, indent + 1)
                lines.append(
                    f"{pad}    int64_t sky_start_{n} = sky_as_int({t_start}, \"range() arguments must be int\", {loc});"
                )
                lines.append(
                    f"{pad}    int64_t sky_stop_{n} = sky_as_int({t_stop}, \"range() arguments must be int\", {loc});"
                )
            lines.append(
                f"{pad}    sky_range_check(sky_start_{n}, sky_stop_{n}, {loc});"
            )
            lines.append(
                f"{pad}    for (int64_t sky_i_{n} = sky_start_{n}; sky_i_{n} < sky_stop_{n}; sky_i_{n}++) {{"
            )
            item = f"sky_int(sky_i_{n})"
        else:
            t = self._emit_expr(stmt.iterable, lines, indent + 1)
            loc = self._loc(stmt.iterable)
            items = self._fresh_temp()
            lines.append(
                f"{pad}    sky_list *{items} = sky_iter_snapshot({t}, {loc});"
            )
            lines.append(
                f"{pad}    for (int64_t sky_i_{n} = 0; sky_i_{n} < {items}->len; sky_i_{n}++) {{"
            )
            item = f"{items}->items[sky_i_{n}]"
        self._scopes.append({})
        if self._needs_cell(stmt.name):
            c = f"sky_c_{stmt.name}_{self._fresh_local()}"
            lines.append(f"{pad}        sky_cell *{c} = sky_alloc_cell();")
            lines.append(f"{pad}        {c}->value = {item};")
            lines.append(f"{pad}        {c}->init = true;")
            self._scopes[-1][stmt.name] = _EmitBinding(c, True, False, None, stmt.name)
        else:
            v = f"sky_v_{stmt.name}_{self._fresh_local()}"
            lines.append(f"{pad}        sky_value {v} = {item};")
            lines.append(f"{pad}        (void){v};")
            self._scopes[-1][stmt.name] = _EmitBinding(v, False, False, None, stmt.name)
        self._emit_block_contents(stmt.body, lines, indent + 2)
        self._scopes.pop()
        lines.append(f"{pad}    }}")
        lines.append(f"{pad}}}")

    def _emit_place(self, node: Node, lines: list[str], indent: int) -> str:
        """The container of an index assignment target, evaluated."""
        if isinstance(node, Index):
            container = self._emit_place(node.object, lines, indent)
            idx = self._emit_expr(node.index, lines, indent)
            t = self._fresh_temp()
            lines.append(
                "    " * indent
                + f"sky_value {t} = sky_index({container}, {idx}, {self._loc(node)});"
            )
            return t
        return self._emit_expr(node, lines, indent)

    # ---------- expressions ----------

    def _emit_expr(self, node: Node, lines: list[str], indent: int) -> str:
        pad = "    " * indent
        if isinstance(node, IntLit):
            if node.value > INT64_MAX:
                raise CodegenError(
                    f"integer literal {node.value} is out of int64 range",
                    node.line,
                    node.column,
                    self._cur_checker.filename,
                )
            return f"sky_int({_c_int(node.value)})"
        if isinstance(node, FloatLit):
            return f"sky_float({node.value!r})"
        if isinstance(node, StrLit):
            nbytes = len(node.value.encode("utf-8"))
            return f"sky_str_value({_c_str(node.value)}, {nbytes})"
        if isinstance(node, BoolLit):
            return f"sky_bool({'true' if node.value else 'false'})"
        if isinstance(node, UnitLit):
            return "sky_unit()"
        if isinstance(node, Name):
            return self._emit_name(node, lines, indent)
        if isinstance(node, ListLit):
            lst = self._fresh_temp()
            lines.append(f"{pad}sky_list *{lst} = sky_list_new({len(node.elements)});")
            for el in node.elements:
                v = self._emit_expr(el, lines, indent)
                lines.append(f"{pad}sky_list_push({lst}, {v});")
            return f"sky_list_value({lst})"
        if isinstance(node, MapLit):
            mp = self._fresh_temp()
            lines.append(f"{pad}sky_map *{mp} = sky_map_new({len(node.entries)});")
            for key_node, value_node in node.entries:
                k = self._emit_expr(key_node, lines, indent)
                v = self._emit_expr(value_node, lines, indent)
                lines.append(f"{pad}sky_map_set({mp}, {k}, {v});")
            return f"sky_map_value({mp})"
        if isinstance(node, FnExpr):
            return self._emit_closure_value(
                node.params, node.body, id(node), lines, indent
            )
        if isinstance(node, OkLit):
            v = self._emit_expr(node.expr, lines, indent)
            return f"sky_result_value(true, {v})"
        if isinstance(node, ErrLit):
            v = self._emit_expr(node.expr, lines, indent)
            return f"sky_err_value({v}, {self._loc(node)})"
        if isinstance(node, TryOp):
            v = self._emit_expr(node.expr, lines, indent)
            loc = self._loc(node)
            t = self._fresh_temp()
            lines.append(f"{pad}sky_value {t} = sky_try_payload({v}, {loc});")
            lines.append(f"{pad}if (!{t}.as.result->ok) return {t};")
            t2 = self._fresh_temp()
            lines.append(f"{pad}sky_value {t2} = {t}.as.result->value;")
            return t2
        if isinstance(node, Index):
            obj = self._emit_expr(node.object, lines, indent)
            idx = self._emit_expr(node.index, lines, indent)
            return f"sky_index({obj}, {idx}, {self._loc(node)})"
        if isinstance(node, Member):
            obj = self._emit_expr(node.object, lines, indent)
            return f'sky_module_get({obj}, "{node.name}", {self._loc(node)})'
        if isinstance(node, Unary):
            if node.op == "-":
                if isinstance(node.expr, IntLit):
                    if node.expr.value > 2**63:
                        raise CodegenError(
                            f"integer literal -{node.expr.value} is out of int64 range",
                            node.line,
                            node.column,
                            self._cur_checker.filename,
                        )
                    if node.expr.value == 2**63:
                        return "sky_int((-9223372036854775807LL - 1LL))"
                    return f"sky_int(-{_c_int(node.expr.value)})"
                v = self._emit_expr(node.expr, lines, indent)
                return f"sky_neg({v}, {self._loc(node)})"
            if node.op == "not":
                v = self._emit_expr(node.expr, lines, indent)
                return f"sky_bool(!sky_require_bool({v}, \"not\", {self._loc(node)}))"
            raise CodegenError(
                f"unsupported unary operator '{node.op}'",
                node.line,
                node.column,
                self._cur_checker.filename,
            )
        if isinstance(node, Binary):
            return self._emit_binary(node, lines, indent)
        if isinstance(node, Call):
            callee = self._emit_expr(node.callee, lines, indent)
            args = [self._emit_expr(arg, lines, indent) for arg in node.args]
            loc = self._loc(node)
            if not args:
                return f"sky_call({callee}, (sky_value *)0, 0, {loc})"
            arr = ", ".join(args)
            return f"sky_call({callee}, (sky_value[]){{{arr}}}, {len(args)}, {loc})"
        raise CodegenError(
            f"unsupported expression {type(node).__name__}",
            node.line,
            node.column,
            self._cur_checker.filename,
        )

    def _emit_binary(self, node: Binary, lines: list[str], indent: int) -> str:
        pad = "    " * indent
        if node.op in ("and", "or"):
            left = self._emit_expr(node.left, lines, indent)
            t = self._fresh_temp()
            lines.append(f"{pad}sky_value {t} = {left};")
            loc = self._loc(node)
            if node.op == "and":
                lines.append(f"{pad}if (sky_require_bool({t}, \"and\", {loc})) {{")
            else:
                lines.append(f"{pad}if (!sky_require_bool({t}, \"or\", {loc})) {{")
            right = self._emit_expr(node.right, lines, indent + 1)
            lines.append(f"{pad}    {t} = {right};")
            lines.append(f"{pad}    sky_require_bool({t}, \"{node.op}\", {loc});")
            lines.append(f"{pad}}}")
            return t
        left = self._emit_expr(node.left, lines, indent)
        right = self._emit_expr(node.right, lines, indent)
        loc = self._loc(node)
        if node.op in ("==", "!="):
            call = f"sky_eq({left}, {right}, {loc})"
            return f"sky_bool({call})" if node.op == "==" else f"sky_bool(!{call})"
        if node.op in ("<", "<=", ">", ">="):
            return f'sky_bool(sky_cmp("{node.op}", {left}, {right}, {loc}))'
        fn = {"+": "sky_add", "-": "sky_sub", "*": "sky_mul", "/": "sky_div", "%": "sky_mod"}.get(node.op)
        if fn is None:
            raise CodegenError(
                f"unsupported operator '{node.op}'",
                node.line,
                node.column,
                self._cur_checker.filename,
            )
        return f"{fn}({left}, {right}, {loc})"

    def _emit_name(self, node: Name, lines: list[str], indent: int) -> str:
        name = node.name
        binding = self._lookup_emit(name)
        if binding is not None:
            if binding.is_cell:
                return (
                    f'sky_cell_read({binding.c_name}, "{name}", {self._loc(node)})'
                )
            if binding.is_top and self._in_fn:
                assert binding.init_flag is not None
                lines.append(
                    "    " * indent
                    + f'sky_check_init({binding.init_flag}, "{name}", {self._loc(node)});'
                )
            return binding.c_name
        if name in self._cur_checker.fns:
            return f"sky_fn_value(&sky_{self._cur_prefix}cl_{name})"
        if name in self._cur_checker.module_aliases:
            info = self._cur_checker.module_aliases[name]
            i = self._module_index[info.path]
            return f"sky_module_value(&sky_m{i}_mod)"
        if name in self._cur_checker.native_aliases:
            module = self._cur_checker.native_aliases[name]
            return f"sky_module_value(&sky_nat_{module}_mod)"
        if name in _BUILTINS:
            return f"sky_fn_value(&sky_cl_bi_{name})"
        raise CodegenError(
            f"undefined name '{name}'",
            node.line,
            node.column,
            self._cur_checker.filename,
        )


def generate(
    source: str,
    filename: str = "<input>",
    base_dir: str | Path | None = None,
) -> str:
    """Compile Skynet source to freestanding C11.

    Raises CodegenError (a SkynetError, with the source location) when
    the program uses something the backend cannot lower, and SkynetError
    for parse errors. Relative imports resolve against `base_dir`
    (default: the filename's directory, else the working directory).
    """
    if filename is None:
        filename = "<input>"
    program = parse_source(source, filename)
    try:
        return _CodeGenerator(program, filename, base_dir=base_dir).generate()
    except CheckError as err:
        if isinstance(err, CodegenError):
            raise
        raise CodegenError(err.message, err.line, err.column, err.filename) from None
