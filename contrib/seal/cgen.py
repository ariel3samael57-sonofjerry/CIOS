#!/usr/bin/env python3
"""SEAL 3.5.0 — C backend: AST to C11, plus native compilation."""
from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys
import tempfile

from ast_nodes import (
    SEAL_VERSION,
    SealError,
    ArrayLit,
    Assign,
    Binary,
    Break,
    Call,
    Continue,
    Expr,
    ExprStmt,
    Field,
    FieldAssign,
    FnDecl,
    For,
    Function,
    If,
    Index,
    IndexAssign,
    Let,
    Literal,
    Match,
    MatchArm,
    MethodCall,
    Name,
    Print,
    Program,
    Range,
    Return,
    Stmt,
    StructLit,
    Unary,
    Unsafe,
    While,
)


C_TYPE = {
    "Int": "long long",
    "i8": "int8_t", "i16": "int16_t", "i32": "int32_t", "i64": "int64_t", "isize": "intptr_t",
    "u8": "uint8_t", "u16": "uint16_t", "u32": "uint32_t", "u64": "uint64_t", "usize": "uintptr_t",
    "Bool": "int",
    "String": "const char*",
    "Unit": "void",
    "Any": "long long",
    "Array": "long long*",
    "Ptr": "void*",
    "Tuple": "long long*",  # simplified
}

_C_RESERVED = {
    "auto", "break", "case", "char", "const", "continue", "default", "do",
    "double", "else", "enum", "extern", "float", "for", "goto", "if",
    "inline", "int", "long", "register", "restrict", "return", "short",
    "signed", "sizeof", "static", "struct", "switch", "typedef", "union",
    "unsigned", "void", "volatile", "while", "_Bool", "_Complex", "_Imaginary",
    "bool", "true", "false",
    "printf", "scanf", "malloc", "free", "NULL", "stdin", "stdout", "stderr",
}

def _c_ident(name: str) -> str:
    # Only mangle C keywords / known conflicts — keep user export names stable
    if name in _C_RESERVED:
        return f"seal_{name}"
    return name

def _c_escape(s: str) -> str:
    out = []
    for ch in s:
        if ch == "\\": out.append("\\\\")
        elif ch == '"': out.append('\\"')
        elif ch == "\n": out.append("\\n")
        elif ch == "\t": out.append("\\t")
        elif ch == "\r": out.append("\\r")
        # Octal, not \xNN: a C hex escape eats every following hex digit,
        # so "\x0d" before "b" silently became "\x0db" (0xdb). Octal
        # escapes take at most 3 digits, so they cannot swallow the next
        # character. (Seal literals cannot express these chars today, but
        # the generic branch must still be safe.)
        elif ord(ch) < 32: out.append(f"\\{ord(ch):03o}")
        else: out.append(ch)
    return "".join(out)

# Builtins the interpreter implements but the C backend does not.
# Calling one natively raises a clean SealError (below) instead of
# emitting a call to an undeclared C function, which used to fail
# confusingly inside gcc.
INTERP_ONLY_BUILTINS = frozenset({
    "assert", "assert_eq", "dir_list", "map_keys", "mem_leaks",
    "mem_stats", "mem_track", "set_items", "slice", "str_join",
    "str_split", "try_file_open",
})

# Seal extern names that bind to a differently-named C symbol.
# libc_memcpy is the raw libc byte-copy (std/ffi); it keeps its own
# Seal name so it cannot shadow the memcpy builtin, and the C backend
# maps it back to libc memcpy at the call site.
_EXTERN_C_ALIAS = {"libc_memcpy": "memcpy"}


SEAL_REGEX_RUNTIME = r"""/* ---- SEAL basic regex engine (regex_match / regex_find) ----
   A small backtracking matcher for a basic regex subset, with the same
   search (unanchored, leftmost-first) semantics as Python's re.search,
   which the interpreter uses. Supported: literals, '.' (any char except
   newline), '*', '+', '?' and '{m}', '{m,}', '{m,n}' (greedy),
   character classes '[...]' with ranges and '[^...]' negation, groups
   '(...)' with '|' alternation, anchors '^' and '$', and escapes \d \D
   \w \W \s \S \n \t \r plus escaped punctuation. Not supported:
   backreferences, lazy quantifiers ('*?' reads as '*'), look-around,
   '\b'. Invalid patterns (unbalanced parens/brackets, trailing
   backslash) never match. A step budget keeps pathological patterns
   from hanging the program; it is passed by pointer so concurrent use
   stays correct. */
static int seal_rx_is_digit(int c) { return c >= '0' && c <= '9'; }
static int seal_rx_is_word(int c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
           (c >= '0' && c <= '9') || c == '_';
}
static int seal_rx_is_space(int c) {
    return c == ' ' || c == '\t' || c == '\n' || c == '\r' ||
           c == '\f' || c == '\v';
}
static int seal_rx_esc_class(int esc, int c) {
    switch (esc) {
        case 'd': return seal_rx_is_digit(c);
        case 'D': return !seal_rx_is_digit(c);
        case 'w': return seal_rx_is_word(c);
        case 'W': return !seal_rx_is_word(c);
        case 's': return seal_rx_is_space(c);
        case 'S': return !seal_rx_is_space(c);
        default: return 0;
    }
}
static int seal_rx_esc_char(int esc) {
    switch (esc) {
        case 'n': return '\n';
        case 't': return '\t';
        case 'r': return '\r';
        default: return esc;
    }
}
static int seal_rx_is_class_esc(int esc) {
    return esc == 'd' || esc == 'D' || esc == 'w' || esc == 'W' ||
           esc == 's' || esc == 'S';
}
static const char *seal_rx_seq(const char *re, const char *end, const char *s,
                               const char *start, const char *send, int *budget);
static int seal_rx_atom_ends(const char *re, const char *atom_end, int kind,
                             const char *s, const char *start, const char *send,
                             int *budget, const char **ends, int max_ends);
/* Match one class body. re points at '['; end is the pattern end. On
   success stores the pointer just past ']' in *next and returns 1 if c
   is in the class, else 0. Returns -1 on a malformed class. */
static int seal_rx_class(const char *re, const char *end, int c, const char **next) {
    int neg = 0, matched = 0, first = 1;
    re++;
    if (re < end && *re == '^') { neg = 1; re++; }
    if (re >= end) return -1;
    while (re < end && (*re != ']' || first)) {
        int lo;
        first = 0;
        if (*re == '\\' && re + 1 < end) {
            int esc = (unsigned char)re[1];
            if (seal_rx_is_class_esc(esc)) {
                if (seal_rx_esc_class(esc, c)) matched = 1;
                re += 2;
                continue;
            }
            lo = seal_rx_esc_char(esc);
            re += 2;
        } else {
            lo = (unsigned char)*re;
            re++;
        }
        if (re + 1 < end && *re == '-' && re[1] != ']') {
            int hi;
            re++;
            if (*re == '\\' && re + 1 < end) {
                hi = seal_rx_esc_char((unsigned char)re[1]);
                re += 2;
            } else {
                hi = (unsigned char)*re;
                re++;
            }
            if (lo <= c && c <= hi) matched = 1;
        } else if (c == lo) {
            matched = 1;
        }
    }
    if (re >= end) return -1;
    *next = re + 1;
    return neg ? !matched : matched;
}
/* Find the ')' matching the '(' at re[-1] (re points just past '('). */
static const char *seal_rx_find_close(const char *re, const char *end) {
    int depth = 0;
    while (re < end) {
        if (*re == '\\' && re + 1 < end) { re += 2; continue; }
        if (*re == '[') {
            re++;
            if (re < end && *re == '^') re++;
            if (re < end && *re == ']') re++;
            while (re < end && *re != ']') {
                if (*re == '\\' && re + 1 < end) re++;
                re++;
            }
            if (re < end) re++;
            continue;
        }
        if (*re == '(') depth++;
        else if (*re == ')') {
            if (depth == 0) return re;
            depth--;
        }
        re++;
    }
    return NULL;
}
/* Parse one atom starting at re. Sets *atom_end just past the atom
   (before any quantifier). Returns the kind (1 literal, 2 any, 3 class,
   4 group, 5 escape) or 0 if the pattern is malformed here. */
static int seal_rx_parse_atom(const char *re, const char *end, const char **atom_end) {
    if (re >= end) return 0;
    if (*re == '(') {
        const char *close = seal_rx_find_close(re + 1, end);
        if (!close) return 0;
        *atom_end = close + 1;
        return 4;
    }
    if (*re == '[') {
        const char *p = re + 1;
        if (p < end && *p == '^') p++;
        if (p < end && *p == ']') p++;
        while (p < end && *p != ']') {
            if (*p == '\\' && p + 1 < end) p++;
            p++;
        }
        if (p >= end) return 0;
        *atom_end = p + 1;
        return 3;
    }
    if (*re == '\\') {
        if (re + 1 >= end) return 0;
        *atom_end = re + 2;
        return 5;
    }
    if (*re == '.') { *atom_end = re + 1; return 2; }
    *atom_end = re + 1;
    return 1;
}
/* Fill ends[] with the text positions just past one match of the atom
   [re, atom_end) at s (0 = no match). Groups contribute one end per
   branch that matches; other atoms contribute at most one. */
static int seal_rx_atom_ends(const char *re, const char *atom_end, int kind,
                             const char *s, const char *start, const char *send,
                             int *budget, const char **ends, int max_ends) {
    if (kind == 1) {
        if (s < send && *s == *re && max_ends > 0) { ends[0] = s + 1; return 1; }
        return 0;
    }
    if (kind == 2) {
        if (s < send && *s != '\n' && max_ends > 0) { ends[0] = s + 1; return 1; }
        return 0;
    }
    if (kind == 3) {
        if (s >= send) return 0;
        const char *next = NULL;
        int m = seal_rx_class(re, atom_end, (unsigned char)*s, &next);
        if (m == 1 && max_ends > 0) { ends[0] = s + 1; return 1; }
        return 0;
    }
    if (kind == 5) {
        if (s >= send) return 0;
        int esc = (unsigned char)re[1];
        int ok;
        if (seal_rx_is_class_esc(esc)) ok = seal_rx_esc_class(esc, (unsigned char)*s);
        else ok = ((unsigned char)*s == (unsigned char)seal_rx_esc_char(esc));
        if (ok && max_ends > 0) { ends[0] = s + 1; return 1; }
        return 0;
    }
    /* Group: one end position per branch that matches. */
    const char *inner = re + 1;
    const char *close = atom_end - 1;
    int n = 0;
    const char *b = inner;
    while (1) {
        const char *bend = b;
        int depth = 0;
        while (bend < close) {
            if (*bend == '\\' && bend + 1 < close) { bend += 2; continue; }
            if (*bend == '[') {
                bend++;
                if (bend < close && *bend == '^') bend++;
                if (bend < close && *bend == ']') bend++;
                while (bend < close && *bend != ']') {
                    if (*bend == '\\' && bend + 1 < close) bend++;
                    bend++;
                }
                if (bend < close) bend++;
                continue;
            }
            if (*bend == '(') depth++;
            else if (*bend == ')') depth--;
            else if (*bend == '|' && depth == 0) break;
            bend++;
        }
        if (n < max_ends) {
            const char *e = seal_rx_seq(b, bend, s, start, send, budget);
            if (e) {
                int dup = 0;
                for (int i = 0; i < n; i++) if (ends[i] == e) dup = 1;
                if (!dup) ends[n++] = e;
            }
        }
        if (bend >= close) break;
        b = bend + 1;
    }
    return n;
}
/* Match the sequence re..end at s. Returns the pointer just past the
   match, or NULL. */
static const char *seal_rx_seq(const char *re, const char *end, const char *s,
                               const char *start, const char *send, int *budget) {
    if (--(*budget) < 0) return NULL;
    while (re < end) {
        if (*re == '^') {
            if (s != start) return NULL;
            re++;
            continue;
        }
        if (*re == '$') {
            if (s == send || (s + 1 == send && *s == '\n')) { re++; continue; }
            return NULL;
        }
        const char *atom_end = NULL;
        int kind = seal_rx_parse_atom(re, end, &atom_end);
        if (!kind) return NULL;
        int qmin = 1, qmax = 1;
        const char *rest = atom_end;
        if (atom_end < end && (*atom_end == '*' || *atom_end == '+' || *atom_end == '?')) {
            char q = *atom_end;
            rest = atom_end + 1;
            if (rest < end && *rest == '?') rest++;
            qmin = (q == '+') ? 1 : 0;
            qmax = (q == '?') ? 1 : -1;
        } else if (atom_end < end && *atom_end == '{') {
            const char *p = atom_end + 1;
            int n1 = 0, has1 = 0, n2 = 0, has2 = 0, comma = 0;
            while (p < end && *p >= '0' && *p <= '9') { n1 = n1 * 10 + (*p - '0'); p++; has1 = 1; }
            if (has1 && p < end && *p == ',') { comma = 1; p++; }
            if (comma) {
                while (p < end && *p >= '0' && *p <= '9') { n2 = n2 * 10 + (*p - '0'); p++; has2 = 1; }
            }
            if (has1 && p < end && *p == '}') {
                qmin = n1;
                qmax = comma ? (has2 ? n2 : -1) : n1;
                rest = p + 1;
            }
            /* Otherwise '{' is not a valid count: leave it as a literal. */
        }
        if (qmin == 1 && qmax == 1) {
            const char *ends[16];
            int n = seal_rx_atom_ends(re, atom_end, kind, s, start, send, budget, ends, 16);
            for (int i = 0; i < n; i++) {
                const char *e = seal_rx_seq(rest, end, ends[i], start, send, budget);
                if (e) return e;
            }
            return NULL;
        }
        /* Quantified: every position reachable with qmin..qmax reps.
           A position records the min/max reps that reach it, because a
           position reachable with 1 rep (e.g. 'aa' in (a|aa)) may also be
           reachable with 2 (e.g. 'a','a'); both counts must stay usable.
           A position re-expanded at a higher rep count can extend the
           reachable set, so re-queue it when its max grows. */
        const char *reach[512];
        int reach_lo[512];
        int reach_hi[512];
        int nr = 0;
        reach[nr] = s; reach_lo[nr] = 0; reach_hi[nr] = 0; nr++;
        const char *frontier[64];
        int nf = 0;
        frontier[nf++] = s;
        int reps = 0;
        int max_reps = (qmax < 0) ? 512 : qmax;
        while (nf > 0 && reps < max_reps) {
            const char *nextf[64];
            int nn = 0;
            for (int i = 0; i < nf; i++) {
                if (--(*budget) < 0) return NULL;
                const char *ends[16];
                int n = seal_rx_atom_ends(re, atom_end, kind, frontier[i], start, send, budget, ends, 16);
                for (int j = 0; j < n; j++) {
                    if (ends[j] == frontier[i]) continue;
                    int seen = -1;
                    for (int k = 0; k < nr; k++) if (reach[k] == ends[j]) seen = k;
                    if (seen < 0 && nr < 512) {
                        reach[nr] = ends[j]; reach_lo[nr] = reps + 1; reach_hi[nr] = reps + 1; nr++;
                        if (nn < 64) nextf[nn++] = ends[j];
                    } else if (seen >= 0 && reps + 1 > reach_hi[seen]) {
                        reach_hi[seen] = reps + 1;
                        if (nn < 64) nextf[nn++] = ends[j];
                    }
                }
            }
            for (int i = 0; i < nn; i++) frontier[i] = nextf[i];
            nf = nn;
            reps++;
        }
        /* Greedy: longest first. */
        for (int i = 0; i < nr; i++) {
            for (int j = i + 1; j < nr; j++) {
                if (reach[j] > reach[i]) {
                    const char *t = reach[i]; reach[i] = reach[j]; reach[j] = t;
                    int tlo = reach_lo[i]; reach_lo[i] = reach_lo[j]; reach_lo[j] = tlo;
                    int thi = reach_hi[i]; reach_hi[i] = reach_hi[j]; reach_hi[j] = thi;
                }
            }
        }
        for (int i = 0; i < nr; i++) {
            if (qmax >= 0 && reach_lo[i] > qmax) continue;
            if (reach_hi[i] < qmin) continue;
            const char *e = seal_rx_seq(rest, end, reach[i], start, send, budget);
            if (e) return e;
        }
        return NULL;
    }
    return s;
}
/* Leftmost search: try each start position in turn. */
static const char *seal_rx_search(const char *pat, const char *s,
                                  const char **mstart, const char **mend) {
    size_t len = strlen(s);
    size_t plen = strlen(pat);
    const char *send = s + len;
    const char *pend = pat + plen;
    int budget = 100000;
    int anchored = (plen > 0 && pat[0] == '^');
    for (size_t off = 0; off <= len; off++) {
        const char *e = seal_rx_seq(pat, pend, s + off, s, send, &budget);
        if (e) { *mstart = s + off; *mend = e; return e; }
        if (anchored || budget <= 0) break;
    }
    return NULL;
}
static int seal_regex_match(const char *pat, const char *s) {
    if (!pat || !s) return 0;
    const char *ms, *me;
    return seal_rx_search(pat, s, &ms, &me) != NULL;
}
static const char* seal_regex_find(const char *pat, const char *s) {
    static char out[1024];
    out[0] = 0;
    if (!pat || !s) return out;
    const char *ms, *me;
    if (!seal_rx_search(pat, s, &ms, &me)) return out;
    size_t n = (size_t)(me - ms);
    if (n > sizeof(out) - 1) n = sizeof(out) - 1;
    memcpy(out, ms, n);
    out[n] = 0;
    return out;
}
"""


class CGenerator:
    def __init__(self, program: Program):
        self.program = program
        self.funcs = {f.name: f for f in program.functions}
        # Names declared extern: their calls name a C symbol directly
        # (see _c_extern_name), unlike user functions.
        self.extern_names = {ex.name for ex in program.externs}
        self.structs = {s.name: s for s in program.structs}
        self.enums = {e.name for e in program.enums}
        # Flatten modules like the checker/interpreter: mod foo { fn bar }
        # becomes foo_bar; pub members are also callable by short name.
        self.module_funcs: list[tuple[str, Function]] = []
        self.module_short: dict[str, str] = {}  # short name -> mangled C name
        for m in program.modules:
            for mf in m.functions:
                mangled = f"{m.name}_{mf.name}"
                self.funcs[mangled] = mf
                self.module_funcs.append((mangled, mf))
                if getattr(mf, "public", False) and mf.name not in self.funcs:
                    self.funcs[mf.name] = mf
                    self.module_short[mf.name] = mangled
        self.lines: list[str] = []
        self.indent = 0
        self.temp = 0
        # nested functions collected as (mangled_name, Function)
        self.nested: list[tuple[str, Function]] = []
        self.nested_map: dict[str, str] = {}  # short name → mangled C name
        self.local_types: dict[str, str] = {}  # C local name → rough type
        self.array_vars: set[str] = set()  # locals holding arrays (not pointers)
        self._collect_nested()

    def _collect_nested(self):
        def walk_stmts(stmts, prefix: str):
            for s in stmts:
                if isinstance(s, FnDecl):
                    mangled = f"{prefix}_{s.function.name}"
                    self.nested.append((mangled, s.function))
                    self.nested_map[s.function.name] = mangled
                    self.funcs[s.function.name] = s.function
                    self.funcs[mangled] = s.function
                    walk_stmts(s.function.body, mangled)
                elif isinstance(s, If):
                    walk_stmts(s.then_body, prefix)
                    walk_stmts(s.else_body, prefix)
                elif isinstance(s, While):
                    walk_stmts(s.body, prefix)
                elif isinstance(s, For):
                    walk_stmts(s.body, prefix)
                elif isinstance(s, Unsafe):
                    walk_stmts(s.body, prefix)
                elif isinstance(s, Match):
                    for arm in s.arms:
                        walk_stmts(arm.body, prefix)
        for f in self.program.functions:
            walk_stmts(f.body, f.name)
        for mangled, mf in self.module_funcs:
            walk_stmts(mf.body, mangled)

    def _c_fn_name(self, name: str) -> str:
        """Resolve short or nested function name to C symbol."""
        if name in self.nested_map:
            return _c_ident(self.nested_map[name])
        if name in self.module_short:
            return _c_ident(self.module_short[name])
        return _c_ident(name)

    def _c_extern_name(self, name: str) -> str:
        """C symbol for an extern declaration: the alias target when
        the Seal name differs (libc_memcpy -> memcpy), else the name
        itself. Deliberately NO _c_ident mangling: an extern names a C
        symbol, so malloc must stay malloc (mangling it to seal_malloc
        used to break the link) and libc_memcpy must become memcpy."""
        return _EXTERN_C_ALIAS.get(name, name)

    def _c_sizeof_type_from_expr(self, e: Expr) -> str:
        # Prefer type-name Names: size_of(i32) style if Name matches a type
        if isinstance(e, Name) and (e.value in C_TYPE or e.value in self.structs or e.value.lstrip("*") in C_TYPE):
            return self._c_type(e.value)
        if isinstance(e, Name):
            # size_of(local): use the local's real C type when known instead
            # of silently assuming long long (wrong for structs, buffers, ...).
            t = self.local_types.get(e.value)
            if t and "(*)" not in t:
                return t
        if isinstance(e, Literal):
            if isinstance(e.value, bool): return "int"
            if isinstance(e.value, int): return "long long"
            if isinstance(e.value, str): return "const char*"
        return "long long"

    def _c_sizeof_expr(self, e: Expr) -> str:
        return f"sizeof({self._c_sizeof_type_from_expr(e)})"

    def emit(self, s: str = ""):
        self.lines.append("    " * self.indent + s)

    def fresh(self, prefix="t"):
        self.temp += 1
        return f"{prefix}{self.temp}"

    def generate(self) -> str:
        self.lines = []
        self.emit(f"/* SEAL_SOURCEMAP: generated by sealc {SEAL_VERSION} */")
        self._header()
        self._runtime()
        self._struct_defs()
        # extern FFI — skip libc symbols already declared by our headers.
        # The check is on the C symbol, not the Seal name: libc_memcpy
        # binds to libc memcpy, so it needs no declaration either.
        _LIBC_KNOWN = {
            "memcpy", "memset", "memmove", "memcmp", "malloc", "calloc", "realloc",
            "free", "puts", "printf", "strlen", "strcmp", "exit", "abort", "write", "read",
        }
        for ex in self.program.externs:
            self.funcs[ex.name] = Function(ex.name, ex.params, ex.return_type, [])
            c_name = self._c_extern_name(ex.name)
            if c_name in _LIBC_KNOWN:
                continue  # provided by string.h / stdlib.h / stdio.h
            ret = self._c_type(ex.return_type)
            params = ", ".join(f"{self._c_type(p.type_name)} {_c_ident(p.name)}" for p in ex.params) or "void"
            self.emit(f"extern {ret} {c_name}({params});")
        if any(self._c_extern_name(ex.name) not in _LIBC_KNOWN for ex in self.program.externs):
            self.emit()
        # forward declarations: top-level + nested
        for f in self.program.functions:
            if f.name == "main":
                continue
            ret = self._c_type(f.return_type)
            params = ", ".join(f"{self._c_type(p.type_name)} {_c_ident(p.name)}" for p in f.params) or "void"
            self.emit(f"{ret} {_c_ident(f.name)}({params});")
        for mangled, nf in self.nested:
            ret = self._c_type(nf.return_type)
            params = ", ".join(f"{self._c_type(p.type_name)} {_c_ident(p.name)}" for p in nf.params) or "void"
            self.emit(f"static {ret} {_c_ident(mangled)}({params});")
        for mangled, mf in self.module_funcs:
            ret = self._c_type(mf.return_type)
            params = ", ".join(f"{self._c_type(p.type_name)} {_c_ident(p.name)}" for p in mf.params) or "void"
            self.emit(f"{ret} {_c_ident(mangled)}({params});")
        self.emit()
        # definitions: nested first, then top-level
        for mangled, nf in self.nested:
            self._emit_function(nf, c_name=mangled, static=True)
        for f in self.program.functions:
            self._function(f)
        for mangled, mf in self.module_funcs:
            self._emit_function(mf, c_name=mangled, static=False)
        return "\n".join(self.lines) + "\n"

    def _c_type(self, t: str) -> str:
        # pointer types: *i32 → int32_t*, **u8 → uint8_t**
        if t.startswith("*"):
            stars = len(t) - len(t.lstrip("*"))
            base = t.lstrip("*")
            return self._c_type(base) + ("*" * stars)
        if t in self.structs:
            return f"struct {_c_ident(t)}"
        return C_TYPE.get(t, "long long")

    def _header(self):
        self.emit(f"/* Generated by SEAL {SEAL_VERSION} — systems build */")
        self.emit("#define _GNU_SOURCE")
        self.emit("#include <stdio.h>")
        self.emit("#include <stdlib.h>")
        self.emit("#include <string.h>")
        self.emit("#include <ctype.h>")
        self.emit("#include <errno.h>")
        self.emit("#include <sys/socket.h>")
        self.emit("#include <netinet/in.h>")
        self.emit("#include <arpa/inet.h>")
        self.emit("#include <netdb.h>")
        self.emit("#include <unistd.h>")
        self.emit("#include <fcntl.h>")
        self.emit("#include <sys/wait.h>")
        self.emit("#include <sys/stat.h>")
        self.emit("#include <unistd.h>")
        self.emit("#include <stdlib.h>")
        self.emit("#include <stdbool.h>")
        self.emit("#include <stdint.h>")
        self.emit("#include <stddef.h>")
        self.emit("#include <pthread.h>")
        self.emit("#include <unistd.h>")
        self.emit("#include <time.h>")
        self.emit()

    def _runtime(self):
        self.emit("static void seal_print_int(long long v) { printf(\"%lld\\n\", v); }")
        self.emit("static void seal_print_bool(int v) { printf(\"%s\\n\", v ? \"true\" : \"false\"); }")
        self.emit("static void seal_print_str(const char *v) { printf(\"%s\\n\", v ? v : \"\"); }")
        self.emit("static void seal_print_unit(void) { printf(\"()\\n\"); }")
        self.emit("static long long seal_len(long long *arr, long long n) { (void)arr; return n; }")
        self.emit("")
        self.emit("typedef struct { long long *data; long long len; long long cap; } seal_buf;")
        self.emit("static seal_buf seal_buf_new(long long cap) {")
        self.emit("    seal_buf b; b.len = 0; b.cap = cap > 0 ? cap : 0;")
        self.emit("    b.data = b.cap ? (long long*)malloc(sizeof(long long) * (size_t)b.cap) : NULL;")
        self.emit("    return b;")
        self.emit("}")
        self.emit("static long long seal_buf_len(seal_buf b) { return b.len; }")
        self.emit("static long long seal_buf_cap(seal_buf b) { return b.cap; }")
        self.emit("static long long seal_buf_push(seal_buf *b, long long v) {")
        self.emit("    if (b->len >= b->cap) {")
        self.emit("        long long nc = b->cap ? b->cap * 2 : 4;")
        self.emit("        b->data = (long long*)realloc(b->data, sizeof(long long) * (size_t)nc);")
        self.emit("        b->cap = nc;")
        self.emit("    }")
        self.emit("    b->data[b->len++] = v; return b->len;")
        self.emit("}")
        self.emit("static long long seal_buf_get(seal_buf b, long long i) { return b.data[i]; }")
        self.emit("static long long seal_buf_set(seal_buf b, long long i, long long v) { b.data[i] = v; return v; }")
        self.emit("static void seal_buf_free(seal_buf *b) { free(b->data); b->data = NULL; b->len = b->cap = 0; }")
        self.emit("")
        self.emit("typedef struct { int is_str; long long i; const char *s; } seal_val;")
        self.emit("typedef struct { const char **keys; seal_val *vals; long long len; long long cap; } seal_map;")
        self.emit("static seal_map seal_map_new(void) { seal_map m; m.keys = NULL; m.vals = NULL; m.len = 0; m.cap = 0; return m; }")
        self.emit("static inline long long seal_map_find(seal_map *m, const char *k) {")
        self.emit("    for (long long i = 0; i < m->len; i++) if (strcmp(m->keys[i], k) == 0) return i; return -1;")
        self.emit("}")
        self.emit("static void seal_map_grow(seal_map *m) {")
        self.emit("    if (m->len < m->cap) return; long long nc = m->cap ? m->cap * 2 : 4;")
        self.emit("    m->keys = (const char**)realloc((void*)m->keys, sizeof(char*)*(size_t)nc);")
        self.emit("    m->vals = (seal_val*)realloc(m->vals, sizeof(seal_val)*(size_t)nc); m->cap = nc;")
        self.emit("}")
        self.emit("static long long seal_map_set(seal_map *m, const char *k, long long v) {")
        self.emit("    long long i = seal_map_find(m, k); seal_val val; val.is_str = 0; val.i = v; val.s = NULL;")
        self.emit("    if (i >= 0) { m->vals[i] = val; return v; }")
        self.emit("    seal_map_grow(m); m->keys[m->len] = k; m->vals[m->len] = val; m->len++; return v;")
        self.emit("}")
        self.emit("static const char* seal_map_set_str(seal_map *m, const char *k, const char *v) {")
        self.emit("    long long i = seal_map_find(m, k); seal_val val; val.is_str = 1; val.i = 0; val.s = v ? v : \"\";")
        self.emit("    if (i >= 0) { m->vals[i] = val; return val.s; }")
        self.emit("    seal_map_grow(m); m->keys[m->len] = k; m->vals[m->len] = val; m->len++; return val.s;")
        self.emit("}")
        self.emit("static long long seal_map_get(seal_map m, const char *k) {")
        self.emit("    long long i = seal_map_find(&m, k); if (i < 0) return 0;")
        self.emit("    return m.vals[i].is_str ? 0 : m.vals[i].i;")
        self.emit("}")
        self.emit("static const char* seal_map_get_str(seal_map m, const char *k) {")
        self.emit("    long long i = seal_map_find(&m, k); if (i < 0) return \"\";")
        self.emit("    return m.vals[i].is_str ? (m.vals[i].s ? m.vals[i].s : \"\") : \"\";")
        self.emit("}")
        self.emit("static inline int seal_map_has(seal_map m, const char *k) { return seal_map_find(&m, k) >= 0; }")
        self.emit("static long long seal_map_len(seal_map m) { return m.len; }")
        self.emit("static void seal_map_clear(seal_map *m) { if (m) m->len = 0; }")
        self.emit("typedef struct { long long *items; long long len; long long cap; } seal_set;")
        self.emit("static seal_set seal_set_new(void) { seal_set s; s.items = NULL; s.len = 0; s.cap = 0; return s; }")
        self.emit("static int seal_set_has(seal_set s, long long v) { for (long long i = 0; i < s.len; i++) if (s.items[i] == v) return 1; return 0; }")
        self.emit("static long long seal_set_add(seal_set *s, long long v) {")
        self.emit("    if (seal_set_has(*s, v)) return s->len;")
        self.emit("    if (s->len >= s->cap) { long long nc = s->cap ? s->cap * 2 : 4;")
        self.emit("        s->items = (long long*)realloc(s->items, sizeof(long long)*(size_t)nc); s->cap = nc; }")
        self.emit("    s->items[s->len++] = v; return s->len;")
        self.emit("}")
        self.emit("static long long seal_set_len(seal_set s) { return s.len; }")
        self.emit("")
        self.emit("static pthread_mutex_t* seal_mutex_new(void) {")
        self.emit("    pthread_mutex_t *m = (pthread_mutex_t*)malloc(sizeof(pthread_mutex_t));")
        self.emit("    pthread_mutex_init(m, NULL); return m;")
        self.emit("}")
        self.emit("static void seal_mutex_lock(pthread_mutex_t *m) { pthread_mutex_lock(m); }")
        self.emit("static void seal_mutex_unlock(pthread_mutex_t *m) { pthread_mutex_unlock(m); }")
        self.emit("typedef void (*seal_thread_fn)(void);")
        self.emit("static void* seal_thread_entry(void *p) { seal_thread_fn f = (seal_thread_fn)p; f(); return NULL; }")
        self.emit("static pthread_t* seal_thread_spawn(seal_thread_fn f) {")
        self.emit("    pthread_t *t = (pthread_t*)malloc(sizeof(pthread_t));")
        self.emit("    pthread_create(t, NULL, seal_thread_entry, (void*)f); return t;")
        self.emit("}")
        self.emit("static long long seal_thread_join(pthread_t *t) { pthread_join(*t, NULL); free(t); return 0; }")
        self.emit("static void seal_thread_sleep_ms(long long ms) {")
        self.emit("    if (ms > 0) { struct timespec ts; ts.tv_sec = ms/1000; ts.tv_nsec = (ms%1000)*1000000L; nanosleep(&ts, NULL); }")
        self.emit("}")
        self.emit("")
        self.emit("static FILE* seal_file_open(const char *path, const char *mode) {")
        self.emit("    FILE *f = fopen(path, mode);")
        self.emit("    if (!f) { fprintf(stderr, \"sealc: file_open failed: %s\\n\", path); exit(1); }")
        self.emit("    return f;")
        self.emit("}")
        self.emit("static const char* seal_file_read(FILE *f, long long n) {")
        self.emit("    static char buf[1 << 20];")
        self.emit("    if (n < 0) n = 0;")
        self.emit("    if (n > (long long)sizeof(buf) - 1) n = (long long)sizeof(buf) - 1;")
        self.emit("    size_t got = fread(buf, 1, (size_t)n, f);")
        self.emit("    buf[got] = '\\0';")
        self.emit("    return buf;")
        self.emit("}")
        self.emit("static long long seal_file_write(FILE *f, const char *s) {")
        self.emit("    size_t n = strlen(s);")
        self.emit("    return (long long)fwrite(s, 1, n, f);")
        self.emit("}")
        self.emit("static void seal_file_close(FILE *f) { if (f) fclose(f); }")
        self.emit("static int seal_file_exists(const char *path) {")
        self.emit("    FILE *f = fopen(path, \"r\"); if (f) { fclose(f); return 1; } return 0;")
        self.emit("}")
        self.emit("")
        # --- strings + try I/O (1.2 native parity) ---
        self.emit("typedef struct { int ok; const char *msg; char *data; long long n; } seal_result;")
        self.emit("static char _seal_str_buf[1 << 20];")
        self.emit("static const char* seal_str_slice(const char *s, long long start, long long end) {")
        self.emit("    if (!s) s = \"\"; long long n = (long long)strlen(s);")
        self.emit("    if (start < 0) start = 0; if (end > n) end = n; if (end < start) end = start;")
        self.emit("    long long len = end - start; if (len > (long long)sizeof(_seal_str_buf) - 1) len = sizeof(_seal_str_buf) - 1;")
        self.emit("    memcpy(_seal_str_buf, s + start, (size_t)len); _seal_str_buf[len] = 0; return _seal_str_buf;")
        self.emit("}")
        self.emit("static int seal_str_contains(const char *s, const char *sub) { return s && sub && strstr(s, sub) != NULL; }")
        self.emit("static int seal_str_starts_with(const char *s, const char *sub) {")
        self.emit("    if (!s || !sub) return 0; size_t n = strlen(sub); return strncmp(s, sub, n) == 0;")
        self.emit("}")
        self.emit("static int seal_str_ends_with(const char *s, const char *sub) {")
        self.emit("    if (!s || !sub) return 0; size_t ns = strlen(s), nsub = strlen(sub);")
        self.emit("    if (nsub > ns) return 0; return strcmp(s + (ns - nsub), sub) == 0;")
        self.emit("}")
        self.emit("static long long seal_str_byte(const char *s, long long i) {")
        self.emit("    if (!s || i < 0 || i >= (long long)strlen(s)) return -1; return (unsigned char)s[i];")
        self.emit("}")
        self.emit("static long long seal_memcpy(long long *dst, long long *src, long long n) {")
        self.emit("    if (dst && src && n > 0) memcpy(dst, src, (size_t)n * sizeof(long long));")
        self.emit("    return n;")
        self.emit("}")
        self.emit("static const char* seal_str_concat(const char *a, const char *b) {")
        self.emit("    if (!a) a = \"\"; if (!b) b = \"\"; size_t na = strlen(a), nb = strlen(b);")
        self.emit("    char *out = (char*)malloc(na + nb + 1); if (!out) return \"\";")
        self.emit("    memcpy(out, a, na); memcpy(out + na, b, nb + 1); return out;")
        self.emit("}")
        self.emit("static const char* seal_str_upper(const char *s) {")
        self.emit("    if (!s) s = \"\"; size_t n = strlen(s); if (n > sizeof(_seal_str_buf)-1) n = sizeof(_seal_str_buf)-1;")
        self.emit("    for (size_t i = 0; i < n; i++) _seal_str_buf[i] = (char)toupper((unsigned char)s[i]); _seal_str_buf[n]=0; return _seal_str_buf;")
        self.emit("}")
        self.emit("static const char* seal_str_lower(const char *s) {")
        self.emit("    if (!s) s = \"\"; size_t n = strlen(s); if (n > sizeof(_seal_str_buf)-1) n = sizeof(_seal_str_buf)-1;")
        self.emit("    for (size_t i = 0; i < n; i++) _seal_str_buf[i] = (char)tolower((unsigned char)s[i]); _seal_str_buf[n]=0; return _seal_str_buf;")
        self.emit("}")
        self.emit("static const char* seal_str_trim(const char *s) {")
        self.emit("    if (!s) return \"\"; while (*s && isspace((unsigned char)*s)) s++;")
        self.emit("    size_t n = strlen(s); while (n > 0 && isspace((unsigned char)s[n-1])) n--;")
        self.emit("    if (n > sizeof(_seal_str_buf)-1) n = sizeof(_seal_str_buf)-1;")
        self.emit("    memcpy(_seal_str_buf, s, n); _seal_str_buf[n]=0; return _seal_str_buf;")
        self.emit("}")
        self.emit("static const char* seal_str_format(const char *fmt, const char *arg) {")
        self.emit("    if (!fmt) fmt = \"\"; if (!arg) arg = \"\";")
        self.emit("    const char *p = strstr(fmt, \"{}\");")
        self.emit("    if (!p) { snprintf(_seal_str_buf, sizeof(_seal_str_buf), \"%s\", fmt); return _seal_str_buf; }")
        self.emit("    long long pre = (long long)(p - fmt);")
        self.emit("    snprintf(_seal_str_buf, sizeof(_seal_str_buf), \"%.*s%s%s\", (int)pre, fmt, arg, p+2);")
        self.emit("    return _seal_str_buf;")
        self.emit("}")
        self.emit("static const char* seal_str_format_i(const char *fmt, long long arg) {")
        self.emit("    char num[64]; snprintf(num, sizeof(num), \"%lld\", arg); return seal_str_format(fmt, num);")
        self.emit("}")
        self.emit("static const char* seal_str_replace(const char *s, const char *old, const char *neu) {")
        self.emit("    if (!s) s = \"\"; if (!old || !*old) { snprintf(_seal_str_buf, sizeof(_seal_str_buf), \"%s\", s); return _seal_str_buf; }")
        self.emit("    if (!neu) neu = \"\"; _seal_str_buf[0]=0; const char *cur = s; char *out = _seal_str_buf;")
        self.emit("    size_t left = sizeof(_seal_str_buf)-1, olen = strlen(old), nlen = strlen(neu);")
        self.emit("    while (*cur && left > 0) { const char *f = strstr(cur, old); if (!f) { snprintf(out, left+1, \"%s\", cur); break; }")
        self.emit("      size_t chunk = (size_t)(f-cur); if (chunk > left) chunk = left; memcpy(out, cur, chunk); out+=chunk; left-=chunk;")
        self.emit("      if (nlen > left) nlen = left; memcpy(out, neu, nlen); out+=nlen; left-=nlen; *out=0; cur = f+olen; }")
        self.emit("    return _seal_str_buf;")
        self.emit("}")
        self.emit("static seal_result seal_try_read_to_string(const char *path) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = 0;")
        self.emit("    FILE *f = fopen(path, \"r\"); if (!f) { r.msg = strerror(errno); return r; }")
        self.emit("    static char buf[1 << 20]; size_t got = fread(buf, 1, sizeof(buf)-1, f); fclose(f); buf[got]=0;")
        self.emit("    r.ok = 1; r.data = buf; r.n = (long long)got; return r;")
        self.emit("}")
        self.emit("static seal_result seal_try_write_string(const char *path, const char *data) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = 0;")
        self.emit("    if (!data) data = \"\"; FILE *f = fopen(path, \"w\"); if (!f) { r.msg = strerror(errno); return r; }")
        self.emit("    size_t n = fwrite(data, 1, strlen(data), f); fclose(f);")
        self.emit("    r.ok = 1; r.n = (long long)n; return r;")
        self.emit("}")
        self.emit("/* --- native TCP (1.6) --- */")
        self.emit("static seal_result seal_tcp_connect(const char *host, long long port) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = -1;")
        self.emit("    char portstr[16]; snprintf(portstr, sizeof(portstr), \"%lld\", port);")
        self.emit("    struct addrinfo hints; memset(&hints, 0, sizeof(hints));")
        self.emit("    hints.ai_family = AF_UNSPEC; hints.ai_socktype = SOCK_STREAM;")
        self.emit("    struct addrinfo *res = NULL;")
        self.emit("    int gai = getaddrinfo(host, portstr, &hints, &res);")
        self.emit("    if (gai != 0) { r.msg = (char*)gai_strerror(gai); return r; }")
        self.emit("    int fd = -1;")
        self.emit("    for (struct addrinfo *p = res; p; p = p->ai_next) {")
        self.emit("        fd = socket(p->ai_family, p->ai_socktype, p->ai_protocol);")
        self.emit("        if (fd < 0) continue;")
        self.emit("        if (connect(fd, p->ai_addr, p->ai_addrlen) == 0) break;")
        self.emit("        close(fd); fd = -1;")
        self.emit("    }")
        self.emit("    freeaddrinfo(res);")
        self.emit("    if (fd < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    r.ok = 1; r.n = fd; return r;")
        self.emit("}")
        self.emit("static seal_result seal_tcp_listen(long long port) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = -1;")
        self.emit("    int fd = socket(AF_INET, SOCK_STREAM, 0);")
        self.emit("    if (fd < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    int yes = 1; setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &yes, sizeof(yes));")
        self.emit("    struct sockaddr_in addr; memset(&addr, 0, sizeof(addr));")
        self.emit("    addr.sin_family = AF_INET; addr.sin_addr.s_addr = htonl(INADDR_ANY);")
        self.emit("    addr.sin_port = htons((uint16_t)port);")
        self.emit("    if (bind(fd, (struct sockaddr*)&addr, sizeof(addr)) < 0) { r.msg = strerror(errno); close(fd); return r; }")
        self.emit("    if (listen(fd, 8) < 0) { r.msg = strerror(errno); close(fd); return r; }")
        self.emit("    r.ok = 1; r.n = fd; return r;")
        self.emit("}")
        self.emit("static seal_result seal_tcp_accept(long long listen_fd) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = -1;")
        self.emit("    int fd = accept((int)listen_fd, NULL, NULL);")
        self.emit("    if (fd < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    r.ok = 1; r.n = fd; return r;")
        self.emit("}")
        self.emit("static long long seal_tcp_send(long long fd, const char *data) {")
        self.emit("    if (!data) data = \"\"; size_t n = strlen(data);")
        self.emit("    ssize_t w = send((int)fd, data, n, 0); return w < 0 ? -1 : (long long)w;")
        self.emit("}")
        self.emit("static const char* seal_tcp_recv(long long fd, long long maxn) {")
        self.emit("    static char buf[1 << 20];")
        self.emit("    if (maxn < 0) maxn = 0; if (maxn > (long long)sizeof(buf)-1) maxn = sizeof(buf)-1;")
        self.emit("    ssize_t got = recv((int)fd, buf, (size_t)maxn, 0);")
        self.emit("    if (got < 0) { buf[0]=0; return buf; }")
        self.emit("    buf[got]=0; return buf;")
        self.emit("}")
        self.emit("static void seal_tcp_close(long long fd) { if (fd >= 0) close((int)fd); }")
        self.emit("/* --- native HTTP (2.1) --- */")
        self.emit("static seal_result seal_http_get(const char *url) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = 0;")
        self.emit("    if (!url || strncmp(url, \"http://\", 7) != 0) { r.msg = \"only http:// supported natively\"; return r; }")
        self.emit("    const char *hoststart = url + 7;")
        self.emit("    const char *slash = strchr(hoststart, '/');")
        self.emit("    char host[256]; char path[1024];")
        self.emit("    if (slash) { size_t hlen = (size_t)(slash - hoststart); if (hlen > sizeof(host)-1) hlen = sizeof(host)-1; memcpy(host, hoststart, hlen); host[hlen]=0; snprintf(path, sizeof(path), \"%s\", slash); }")
        self.emit("    else { snprintf(host, sizeof(host), \"%s\", hoststart); snprintf(path, sizeof(path), \"/\"); }")
        self.emit("    char *portstr = \"80\";")
        self.emit("    char hostonly[256]; snprintf(hostonly, sizeof(hostonly), \"%s\", host);")
        self.emit("    char *colon = strchr(hostonly, ':'); if (colon) { *colon = 0; portstr = colon + 1; }")
        self.emit("    struct addrinfo hints; memset(&hints, 0, sizeof(hints)); hints.ai_family = AF_UNSPEC; hints.ai_socktype = SOCK_STREAM;")
        self.emit("    struct addrinfo *res = NULL; int gai = getaddrinfo(hostonly, portstr, &hints, &res);")
        self.emit("    if (gai != 0) { r.msg = (char*)gai_strerror(gai); return r; }")
        self.emit("    int fd = -1; for (struct addrinfo *p = res; p; p = p->ai_next) { fd = socket(p->ai_family, p->ai_socktype, p->ai_protocol); if (fd < 0) continue; if (connect(fd, p->ai_addr, p->ai_addrlen) == 0) break; close(fd); fd = -1; }")
        self.emit("    freeaddrinfo(res); if (fd < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    char req[2048]; snprintf(req, sizeof(req), \"GET %s HTTP/1.0\\r\\nHost: %s\\r\\nConnection: close\\r\\n\\r\\n\", path, hostonly);")
        self.emit("    send(fd, req, strlen(req), 0);")
        self.emit("    static char buf[1 << 20]; size_t got = 0;")
        self.emit("    while (got < sizeof(buf)-1) { ssize_t n = recv(fd, buf + got, sizeof(buf)-1-got, 0); if (n <= 0) break; got += (size_t)n; }")
        self.emit("    buf[got] = 0; close(fd);")
        self.emit("    char *body = strstr(buf, \"\\r\\n\\r\\n\"); if (body) body += 4; else body = buf;")
        self.emit("    r.ok = 1; r.data = body; r.n = (long long)strlen(body); return r;")
        self.emit("}")
        self.emit("/* --- process / env / time (1.7) --- */")
        self.emit("static long long seal_time_now(void) { return (long long)time(NULL); }")
        self.emit("static long long seal_time_now_ms(void) {")
        self.emit("    struct timespec ts; clock_gettime(CLOCK_REALTIME, &ts);")
        self.emit("    return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;")
        self.emit("}")
        self.emit("static const char* seal_env_get(const char *key) {")
        self.emit("    const char *v = getenv(key); return v ? v : \"\";")
        self.emit("}")
        self.emit("static int seal_dir_create(const char *path) {")
        self.emit("    if (!path) return 0;")
        self.emit("    return mkdir(path, 0755) == 0 || errno == EEXIST;")
        self.emit("}")
        self.emit("static int seal_file_remove(const char *path) {")
        self.emit("    return path && unlink(path) == 0;")
        self.emit("}")
        self.emit("static int seal_env_set(const char *k, const char *v) {")
        self.emit("    return k && v && setenv(k, v, 1) == 0;")
        self.emit("}")
        self.emit("static int seal_path_exists(const char *path) {")
        self.emit("    struct stat st; return path && stat(path, &st) == 0;")
        self.emit("}")
        self.emit("static long long seal_process_spawn(const char *cmd) {")
        self.emit("    pid_t pid = fork();")
        self.emit("    if (pid < 0) return -1;")
        self.emit("    if (pid == 0) {")
        self.emit("        execl(\"/bin/sh\", \"sh\", \"-c\", cmd, (char*)NULL);")
        self.emit("        _exit(127);")
        self.emit("    }")
        self.emit("    return (long long)pid;")
        self.emit("}")
        self.emit("static long long seal_process_wait(long long pid) {")
        self.emit("    int status = 0;")
        self.emit("    if (waitpid((pid_t)pid, &status, 0) < 0) return -1;")
        self.emit("    if (WIFEXITED(status)) return WEXITSTATUS(status);")
        self.emit("    return -1;")
        self.emit("}")
        self.emit("static const char* seal_json_get(const char *s, const char *key) {")
        self.emit("    static char out[4096]; out[0] = 0;")
        self.emit("    if (!s || !key) return out;")
        self.emit("    char needle[256];")
        self.emit("    snprintf(needle, sizeof(needle), \"%c%s%c:\", 34, key, 34);")
        self.emit("    const char *p = strstr(s, needle); if (!p) return out;")
        self.emit("    p = strchr(p, ':'); if (!p) return out; p++;")
        self.emit("    while (*p == ' ') p++;")
        self.emit("    if (*p == 34) { p++; const char *e = strchr(p, 34);")
        self.emit("      if (e) { size_t n = (size_t)(e - p); if (n > sizeof(out)-1) n = sizeof(out)-1; memcpy(out, p, n); out[n] = 0; }")
        self.emit("    } else { size_t n = 0; while (p[n] && p[n] != ',' && p[n] != '}' && n < sizeof(out)-1) { out[n] = p[n]; n++; } out[n] = 0; }")
        self.emit("    return out;")
        self.emit("}")
        self.emit("static int seal_json_has(const char *s, const char *key) {")
        self.emit("    if (!s || !key) return 0;")
        self.emit("    char needle[256];")
        self.emit("    snprintf(needle, sizeof(needle), \"%c%s%c:\", 34, key, 34);")
        self.emit("    return strstr(s, needle) != NULL;")
        self.emit("}")
        self.emit(SEAL_REGEX_RUNTIME)
        self.emit("static long long seal_hash_fnv(const char *s) {")
        self.emit("    unsigned int h = 2166136261u;")
        self.emit("    if (!s) return 0;")
        self.emit("    for (const unsigned char *p = (const unsigned char*)s; *p; p++) { h ^= *p; h *= 16777619u; }")
        self.emit("    return (long long)h;")
        self.emit("}")
        # seal_regex_match / seal_regex_find live in SEAL_REGEX_RUNTIME above.
        self.emit("static int seal_argc = 0; static char **seal_argv = NULL;")
        self.emit("static long long seal_args_count(void) { return (long long)seal_argc; }")
        self.emit("static const char* seal_args_get(long long i) {")
        self.emit('    if (i < 0 || i >= seal_argc || !seal_argv) return ""; return seal_argv[i];')
        self.emit("}")
        self.emit("static const char* seal_path_join(const char *a, const char *b) {")
        self.emit("    static char buf[1024]; snprintf(buf, sizeof(buf), \"%s/%s\", a ? a : \"\", b ? b : \"\"); return buf;")
        self.emit("}")
        self.emit("static seal_result seal_try_process_spawn(const char *cmd) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = -1;")
        self.emit("    pid_t pid = fork();")
        self.emit("    if (pid < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    if (pid == 0) { execl(\"/bin/sh\", \"sh\", \"-c\", cmd, (char*)NULL); _exit(127); }")
        self.emit("    r.ok = 1; r.n = (long long)pid; return r;")
        self.emit("}")
        self.emit("static seal_result seal_try_process_wait(long long pid) {")
        self.emit("    seal_result r; r.ok = 0; r.msg = \"\"; r.data = NULL; r.n = -1;")
        self.emit("    int status = 0;")
        self.emit("    if (waitpid((pid_t)pid, &status, 0) < 0) { r.msg = strerror(errno); return r; }")
        self.emit("    r.ok = 1;")
        self.emit("    r.n = WIFEXITED(status) ? WEXITSTATUS(status) : -1;")
        self.emit("    return r;")
        self.emit("}")
        self.emit("static long long seal_map_get_or(seal_map m, const char *k, long long def) {")
        self.emit("    long long i = seal_map_find(&m, k); if (i < 0) return def;")
        self.emit("    return m.vals[i].is_str ? def : m.vals[i].i;")
        self.emit("}")
        self.emit()
        self.emit()

    def _struct_defs(self):
        for s in self.program.structs:
            self.emit(f"struct {_c_ident(s.name)} {{")
            self.indent += 1
            for f in s.fields:
                self.emit(f"{self._c_type(f.type_name)} {_c_ident(f.name)};")
            self.indent -= 1
            self.emit("};")
            self.emit()

    def _function(self, f: Function):
        if f.name == "main":
            self.emit("int main(int argc, char **argv) { seal_argc = argc - 1; seal_argv = argv + 1;")
            self.indent += 1
            self.local_types = {}  # locals are per-function; never leak across fns
            self.array_vars = set()
            self._body(f.body, is_main=True)
            self.emit("return 0;")
            self.indent -= 1
            self.emit("}")
            self.emit()
            return
        self._emit_function(f, c_name=f.name, static=False)

    def _emit_function(self, f: Function, c_name: str, static: bool):
        ret = self._c_type(f.return_type)
        params = ", ".join(f"{self._c_type(p.type_name)} {_c_ident(p.name)}" for p in f.params) or "void"
        # export fn → globally visible; nested stay static
        if getattr(f, "exported", False):
            prefix = ""  # exported symbol
        elif static:
            prefix = "static "
        else:
            prefix = ""
        self.emit(f"{prefix}{ret} {_c_ident(c_name)}({params}) {{")
        self.indent += 1
        # Locals are per-function; seed with parameter types so print/concat
        # of String params (and size_of of params) see the real type.
        self.local_types = {p.name: self._c_type(p.type_name) for p in f.params}
        self.array_vars = {p.name for p in f.params if p.type_name == "Array"}
        self._body(f.body, is_main=False, return_type=f.return_type)
        if f.return_type != "Unit":
            if f.return_type in self.structs:
                self.emit(f"return ({self._c_type(f.return_type)}){{0}};")
            else:
                self.emit("return 0;")
        self.indent -= 1
        self.emit("}")
        self.emit()

    def _body(self, body: list[Stmt], is_main: bool = False, return_type: str = "Unit"):
        for s in body:
            self._stmt(s, is_main=is_main, return_type=return_type)

    def _stmt(self, s: Stmt, is_main: bool = False, return_type: str = "Unit"):
        if isinstance(s, Let):
            ctype = self._guess_type(s.expr)
            self.local_types[s.name] = ctype
            if isinstance(s.expr, ArrayLit):
                self.array_vars.add(s.name)
            elif isinstance(s.expr, Name) and s.expr.value in self.array_vars:
                self.array_vars.add(s.name)
            elif isinstance(s.expr, Call):
                _f = self.funcs.get(s.expr.name)
                if _f is not None and _f.return_type == "Array":
                    self.array_vars.add(s.name)
            if ctype == "long long (*)":
                self.emit(f"long long (*{_c_ident(s.name)})(long long) = {self._expr(s.expr)};")
            else:
                self.emit(f"{ctype} {_c_ident(s.name)} = {self._expr(s.expr)};")
        elif isinstance(s, Assign):
            self.emit(f"{_c_ident(s.name)} = {self._expr(s.expr)};")
        elif isinstance(s, IndexAssign):
            self.emit(f"{self._expr(s.array)}[{self._expr(s.index)}] = {self._expr(s.value)};")
        elif isinstance(s, FieldAssign):
            self.emit(f"{self._expr(s.object)}.{_c_ident(s.name)} = {self._expr(s.value)};")
        elif isinstance(s, Print):
            self._print(s.expr)
        elif isinstance(s, Return):
            if is_main:
                if s.expr is not None:
                    self.emit(f"(void)({self._expr(s.expr)});")
                self.emit("return 0;")
            else:
                if s.expr is None or return_type == "Unit":
                    self.emit("return;")
                else:
                    self.emit(f"return {self._expr(s.expr)};")
        elif isinstance(s, If):
            self.emit(f"if ({self._expr(s.condition)}) {{")
            self.indent += 1
            self._body(s.then_body, is_main=is_main, return_type=return_type)
            self.indent -= 1
            if s.else_body:
                self.emit("} else {")
                self.indent += 1
                self._body(s.else_body, is_main=is_main, return_type=return_type)
                self.indent -= 1
            self.emit("}")
        elif isinstance(s, While):
            self.emit(f"while ({self._expr(s.condition)}) {{")
            self.indent += 1
            self._body(s.body, is_main=is_main, return_type=return_type)
            self.indent -= 1
            self.emit("}")
        elif isinstance(s, For):
            # Only ranges and array literals are supported natively: C arrays
            # carry no length, so iterating a named array cannot be done
            # correctly. Fail loudly instead of emitting a loop that never
            # runs (old code stubbed the length to 0 / dropped the loop
            # behind a comment).
            if isinstance(s.iterable, Range):
                start = self._expr(s.iterable.start)
                end = self._expr(s.iterable.end)
                var = _c_ident(s.var)
                self.emit(f"for (long long {var} = {start}; {var} < {end}; {var}++) {{")
                self.indent += 1
                self._body(s.body, is_main=is_main, return_type=return_type)
                self.indent -= 1
                self.emit("}")
            elif isinstance(s.iterable, ArrayLit):
                # simple array iteration; ArrayLit: we know the length.
                arr = self._expr(s.iterable)
                n = self.fresh("n")
                i = self.fresh("i")
                var = _c_ident(s.var)
                length = str(len(s.iterable.elements))
                self.emit(f"{{")
                self.indent += 1
                self.emit(f"long long* _arr = {arr};")
                self.emit(f"long long {n} = {length};")
                self.emit(f"for (long long {i} = 0; {i} < {n}; {i}++) {{")
                self.indent += 1
                self.emit(f"long long {var} = _arr[{i}];")
                self._body(s.body, is_main=is_main, return_type=return_type)
                self.indent -= 1
                self.emit("}")
                self.indent -= 1
                self.emit("}")
            else:
                if isinstance(s.iterable, Name):
                    what = f"array variable {s.iterable.value!r}"
                else:
                    what = f"{type(s.iterable).__name__} iterable"
                raise SealError(
                    f"C backend: for loop over {what} is not supported natively; "
                    "only ranges (0..n) and array literals are supported. "
                    "Run with `sealc run` (interpreter) instead."
                )
        elif isinstance(s, Break):
            self.emit("break;")
        elif isinstance(s, Continue):
            self.emit("continue;")
        elif isinstance(s, FnDecl):
            pass
        elif isinstance(s, Unsafe):
            self.emit("/* unsafe */")
            self._body(s.body, is_main=is_main, return_type=return_type)
        elif isinstance(s, Match):
            for arm in s.arms:
                if arm.variant not in ("Ok", "ok", "Err", "err"):
                    raise SealError(
                        f"C backend: match arm {arm.variant!r} is not supported natively; "
                        "only Result arms (Ok/Err) are supported. "
                        "Run with `sealc run` (interpreter) instead."
                    )
            tmp = self.fresh("match")
            self.emit(f"seal_result {tmp} = {self._expr(s.expr)};")
            first = True
            for arm in s.arms:
                kw = "if" if first else "else if"
                first = False
                if arm.variant in ("Ok", "ok"):
                    self.emit(f"{kw} ({tmp}.ok) {{")
                    self.indent += 1
                    if arm.binding:
                        # Dual payload: string data + integer n (fd / pid / count)
                        prefer_str = False
                        if isinstance(s.expr, Call) and s.expr.name in (
                            "try_read_to_string", "http_get", "file_read",
                        ):
                            prefer_str = True
                        # Also prefer string for common result variables
                        if isinstance(s.expr, Name) and s.expr.value in ("r", "body", "data", "resp"):
                            prefer_str = True
                        self.local_types[arm.binding + "__fd"] = "long long"
                        self.emit(f"long long {_c_ident(arm.binding)}__fd = {tmp}.n;")
                        self.emit(f"long long {_c_ident(arm.binding)}_n = {tmp}.n;")
                        self.emit(f"const char *{_c_ident(arm.binding)}_s = {tmp}.data ? {tmp}.data : \"\";")
                        if prefer_str:
                            self.local_types[arm.binding] = "const char*"
                            self.emit(f"const char *{_c_ident(arm.binding)} = {tmp}.data ? {tmp}.data : \"\";")
                        else:
                            self.local_types[arm.binding] = "long long"
                            self.emit(f"long long {_c_ident(arm.binding)} = {tmp}.n;")
                    self._body(arm.body, is_main=is_main, return_type=return_type)
                    self.indent -= 1
                    self.emit("}")
                else:
                    self.emit(f"{kw} (!{tmp}.ok) {{")
                    self.indent += 1
                    if arm.binding:
                        self.emit(f"const char *{_c_ident(arm.binding)} = {tmp}.msg ? {tmp}.msg : \"error\";")
                    self._body(arm.body, is_main=is_main, return_type=return_type)
                    self.indent -= 1
                    self.emit("}")
        elif isinstance(s, ExprStmt):
            self.emit(f"(void)({self._expr(s.expr)});")
        else:
            raise SealError(f"internal: unsupported statement {type(s).__name__} in C generator")

    def _print(self, e: Expr):
        if isinstance(e, Literal):
            if isinstance(e.value, bool):
                self.emit(f"seal_print_bool({1 if e.value else 0});")
            elif isinstance(e.value, int):
                self.emit(f"seal_print_int({e.value}LL);")
            elif isinstance(e.value, str):
                self.emit(f'seal_print_str("{_c_escape(e.value)}");')
            else:
                self.emit("seal_print_unit();")
            return
        if isinstance(e, Call) and e.name == "len":
            if isinstance(e.args[0], ArrayLit):
                self.emit(f"seal_print_int({len(e.args[0].elements)}LL);")
            else:
                raise SealError(
                    "C backend: len() is only supported on array literals natively; "
                    "C arrays carry no length. Run with `sealc run` (interpreter) instead."
                )
            return
        if isinstance(e, Call) and e.name in ("file_read", "str_slice", "str_upper", "str_lower", "str_trim", "str_replace", "str_format", "map_get_str", "tcp_recv", "env_get", "json_get", "path_join"):
            self.emit(f"seal_print_str({self._expr(e)});")
            return
        if isinstance(e, Call) and e.name in (
            "file_exists", "path_exists", "map_has", "set_has",
            "str_contains", "str_starts_with", "str_ends_with",
            "json_has", "regex_match", "dir_create", "file_remove",
            "env_set",
        ):
            # Bool-returning builtins: the interpreter prints true/false.
            self.emit(f"seal_print_bool({self._expr(e)});")
            return
        if isinstance(e, Call) and e.name == "args_count":
            # A count, not a bool (kept separate from the int-typed
            # bool builtins below).
            self.emit(f"seal_print_int({self._expr(e)});")
            return
        if isinstance(e, Call) and e.name in ("str_len", "str_ptr"):
            if e.name == "str_len":
                self.emit(f"seal_print_int({self._expr(e)});")
            else:
                self.emit(f"seal_print_int((long long)(uintptr_t){self._expr(e)});")
            return
        if isinstance(e, Name):
            if e.value in self.array_vars:
                raise SealError(
                    f"C backend: cannot print array variable {e.value!r} natively; "
                    "printing an array would print its address. "
                    "Print elements instead, or run with `sealc run` (interpreter)."
                )
            t = self.local_types.get(e.value, "long long")
            if t in ("const char*", "char*"):
                self.emit(f"seal_print_str({_c_ident(e.value)});")
            elif t == "int":
                self.emit(f"seal_print_bool({_c_ident(e.value)});")
            else:
                self.emit(f"seal_print_int((long long){_c_ident(e.value)});")
            return
        if isinstance(e, Call):
            f = self.funcs.get(e.name)
            if f:
                rt = f.return_type
                if rt == "Array":
                    raise SealError(
                        "C backend: cannot print an array value natively; "
                        "printing an array would print its address. "
                        "Print elements instead, or run with `sealc run` (interpreter)."
                    )
                if rt == "Bool":
                    self.emit(f"seal_print_bool({self._expr(e)});")
                elif rt == "String":
                    self.emit(f"seal_print_str({self._expr(e)});")
                elif rt == "Unit":
                    self.emit(f"(void)({self._expr(e)}); seal_print_unit();")
                else:
                    self.emit(f"seal_print_int({self._expr(e)});")
                return
        if isinstance(e, Field) or isinstance(e, Index):
            self.emit(f"seal_print_int({self._expr(e)});")
            return
        if isinstance(e, Binary) and e.op in ("==", "!=", "<", "<=", ">", ">=", "&&", "||"):
            self.emit(f"seal_print_bool({self._expr(e)});")
            return
        if isinstance(e, Binary) and e.op == "+" and (
            self._is_string_expr(e.left) or self._is_string_expr(e.right)
        ):
            self.emit(f"seal_print_str({self._expr(e)});")
            return
        if isinstance(e, Unary) and e.op == "!":
            self.emit(f"seal_print_bool({self._expr(e)});")
            return
        if self._guess_type(e) == "int":
            # Any other int-typed (i.e. Bool) expression: method calls
            # returning Bool, bool-typed names the earlier branches
            # missed, etc.
            self.emit(f"seal_print_bool({self._expr(e)});")
            return
        if self._is_string_expr(e):
            self.emit(f"seal_print_str({self._expr(e)});")
            return
        if isinstance(e, ArrayLit):
            raise SealError(
                "C backend: cannot print an array literal natively; "
                "printing an array would print its address. "
                "Print elements instead, or run with `sealc run` (interpreter)."
            )
        self.emit(f"seal_print_int({self._expr(e)});")

    def _is_string_expr(self, e: Expr) -> bool:
        """Best-effort check: does this expression hold a Seal String?"""
        if isinstance(e, Literal):
            return isinstance(e.value, str)
        if isinstance(e, Name):
            return self.local_types.get(e.value) in ("const char*", "char*")
        if isinstance(e, Binary) and e.op == "+":
            return self._is_string_expr(e.left) or self._is_string_expr(e.right)
        if isinstance(e, Call):
            return self._guess_type(e) in ("const char*", "char*")
        if isinstance(e, Field) and isinstance(e.object, Name):
            t = self.local_types.get(e.object.value, "")
            if t.startswith("struct "):
                st = self.structs.get(t[len("struct "):])
                if st is not None:
                    for fd in st.fields:
                        if fd.name == e.name:
                            return self._c_type(fd.type_name) in ("const char*", "char*")
        return False

    def _guess_type(self, e: Expr) -> str:
        if isinstance(e, Literal):
            if isinstance(e.value, bool): return "int"
            if isinstance(e.value, int): return "long long"
            if isinstance(e.value, str): return "const char*"
            return "void*"
        if isinstance(e, ArrayLit): return "long long*"
        if isinstance(e, StructLit): return f"struct {_c_ident(e.name)}"
        if isinstance(e, Name) and e.value in self.funcs:
            return "long long (*)"  # marker; special-cased in Let
        if isinstance(e, Name):
            # `let b = a;` keeps a's type (previously defaulted to long long,
            # so string aliases printed as integers).
            return self.local_types.get(e.value, "long long")
        if isinstance(e, Unary) and e.op == "&":
            return "long long*"
        if isinstance(e, Unary) and e.op == "*":
            return "long long"
        if isinstance(e, Call):
            if e.name == "buf_new": return "seal_buf"
            if e.name == "map_new": return "seal_map"
            if e.name == "map_get_str": return "const char*"
            if e.name == "vec_new": return "seal_buf"
            if e.name == "mutex_new": return "pthread_mutex_t*"
            if e.name == "thread_spawn": return "pthread_t*"
            if e.name == "set_new": return "seal_set"
            if e.name in ("map_has", "set_has"): return "int"
            if e.name == "file_open": return "FILE*"
            if e.name == "file_read": return "const char*"
            if e.name in ("str_slice", "str_upper", "str_lower", "str_trim", "str_replace", "str_format"): return "const char*"
            if e.name in ("str_contains", "str_starts_with", "str_ends_with"): return "int"
            if e.name in ("try_read_to_string", "try_write_string", "tcp_connect", "tcp_listen", "tcp_accept", "http_get"): return "seal_result"
            if e.name == "tcp_send": return "long long"
            if e.name == "tcp_recv": return "const char*"
            if e.name == "tcp_close": return "long long"
            if e.name in ("time_now", "time_now_ms", "process_spawn", "process_wait", "map_get_or"): return "long long"
            if e.name in ("try_process_spawn", "try_process_wait"): return "seal_result"
            if e.name == "env_get": return "const char*"
            if e.name in ("json_get", "path_join", "dir_list", "args_get", "regex_find"): return "const char*"
            if e.name in ("json_has", "regex_match"): return "int"
            if e.name == "hash_fnv": return "long long"
            if e.name == "regex_match": return "int"
            if e.name == "args_count": return "long long"
            if e.name in ("dir_create", "file_remove", "env_set"): return "int"
            if e.name == "path_exists": return "int"
            if e.name == "file_exists": return "int"
            if e.name in ("len", "abs", "min", "max", "buf_len", "buf_cap", "buf_push", "buf_get", "buf_set", "buf_free", "file_write", "file_close"):
                return "long long"
            if e.name in ("size_of", "align_of"): return "long long"
            f = self.funcs.get(e.name)
            if f: return self._c_type(f.return_type)
        if isinstance(e, MethodCall):
            f = self.funcs.get(e.method)
            if f: return self._c_type(f.return_type)
            return "long long"
        if isinstance(e, Field) or isinstance(e, Index): return "long long"
        if isinstance(e, Binary) and e.op in ("==", "!=", "<", "<=", ">", ">=", "&&", "||"): return "int"
        if isinstance(e, Unary) and e.op == "!": return "int"
        if isinstance(e, Binary) and e.op == "+":
            if self._is_string_expr(e.left) or self._is_string_expr(e.right):
                return "const char*"
        return "long long"

    def _expr(self, e: Expr) -> str:
        if isinstance(e, Literal):
            if e.value is None: return "0"
            if isinstance(e.value, bool): return "1" if e.value else "0"
            if isinstance(e.value, int): return f"{e.value}LL"
            if isinstance(e.value, str): return f'"{_c_escape(e.value)}"'
            raise SealError(f"internal: unsupported literal value {e.value!r} in C generator")
        if isinstance(e, Name):
            # if this name is a known function, treat as function pointer value
            if e.value in self.funcs and e.value not in self.structs:
                return f"((long long(*)(long long)){self._c_fn_name(e.value)})"
            return _c_ident(e.value)
        if isinstance(e, Unary):
            if e.op == "!": return f"(!{self._expr(e.right)})"
            if e.op == "~": return f"(~{self._expr(e.right)})"
            if e.op == "&": return f"(&{self._expr(e.right)})"
            if e.op == "*": return f"(*{self._expr(e.right)})"
            if e.op == "-": return f"(-{self._expr(e.right)})"
            raise SealError(f"internal: unsupported unary operator {e.op!r} in C generator")
        if isinstance(e, Binary):
            if e.op == "+":
                if isinstance(e.left, Literal) and isinstance(e.left.value, str) and \
                   isinstance(e.right, Literal) and isinstance(e.right.value, str):
                    return f'"{_c_escape(e.left.value + e.right.value)}"'
                if self._is_string_expr(e.left) or self._is_string_expr(e.right):
                    # String concat (checker guarantees both sides are String
                    # here); previously fell through to C pointer arithmetic.
                    return f"seal_str_concat({self._expr(e.left)}, {self._expr(e.right)})"
            # string equality
            if e.op in ("==", "!="):
                left_str = isinstance(e.left, Literal) and isinstance(e.left.value, str)
                right_str = isinstance(e.right, Literal) and isinstance(e.right.value, str)
                # also if local type is const char*
                lt = self.local_types.get(getattr(e.left, "value", None), "")
                rt = self.local_types.get(getattr(e.right, "value", None), "")
                if left_str or right_str or "char" in lt or "char" in rt:
                    cmp = f"strcmp({self._expr(e.left)}, {self._expr(e.right)}) == 0"
                    return f"({cmp})" if e.op == "==" else f"(!{cmp})"
            op_map = {
                "&&": "&&", "||": "||",
                "==": "==", "!=": "!=",
                "<": "<", "<=": "<=", ">": ">", ">=": ">=",
                "+": "+", "-": "-", "*": "*", "/": "/", "%": "%",
                "&": "&", "|": "|", "^": "^", "<<": "<<", ">>": ">>",
            }
            if e.op not in op_map:
                raise SealError(f"internal: unsupported binary operator {e.op!r} in C generator")
            op = op_map[e.op]
            return f"({self._expr(e.left)} {op} {self._expr(e.right)})"
        if isinstance(e, Call):
            if e.name == "len":
                if isinstance(e.args[0], ArrayLit):
                    return f"{len(e.args[0].elements)}LL"
                raise SealError(
                    "C backend: len() is only supported on array literals natively; "
                    "C arrays carry no length. Run with `sealc run` (interpreter) instead."
                )
            if e.name == "abs":
                a = self._expr(e.args[0])
                return f"(({a}) < 0 ? -({a}) : ({a}))"
            if e.name == "min":
                a, b = self._expr(e.args[0]), self._expr(e.args[1])
                return f"(({a}) < ({b}) ? ({a}) : ({b}))"
            if e.name == "max":
                a, b = self._expr(e.args[0]), self._expr(e.args[1])
                return f"(({a}) > ({b}) ? ({a}) : ({b}))"
            if e.name == "size_of":
                return f"((long long){self._c_sizeof_expr(e.args[0])})"
            if e.name == "align_of":
                return f"((long long)_Alignof({self._c_sizeof_type_from_expr(e.args[0])}))"
            if e.name == "buf_new":
                return f"seal_buf_new({self._expr(e.args[0])})"
            if e.name == "buf_len":
                return f"seal_buf_len({self._expr(e.args[0])})"
            if e.name == "buf_cap":
                return f"seal_buf_cap({self._expr(e.args[0])})"
            if e.name == "buf_push":
                return f"seal_buf_push(&{self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "buf_get":
                return f"seal_buf_get({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "buf_set":
                return f"seal_buf_set({self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(e.args[2])})"
            if e.name == "buf_free":
                return f"(seal_buf_free(&{self._expr(e.args[0])}), 0)"
            if e.name == "map_new":
                return "seal_map_new()"
            if e.name == "map_set":
                val = e.args[2]
                if isinstance(val, Literal) and isinstance(val.value, str):
                    return f"((long long)(uintptr_t)seal_map_set_str(&{self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(val)}))"
                return f"seal_map_set(&{self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(e.args[2])})"
            if e.name == "map_get":
                return f"seal_map_get({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "map_get_str":
                return f"seal_map_get_str({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "map_has":
                return f"seal_map_has({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "map_len":
                return f"seal_map_len({self._expr(e.args[0])})"
            if e.name == "map_clear":
                return f"(seal_map_clear(&{self._expr(e.args[0])}), 0)"
            if e.name == "set_new":
                return "seal_set_new()"
            if e.name == "set_add":
                return f"seal_set_add(&{self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "set_has":
                return f"seal_set_has({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "set_len":
                return f"seal_set_len({self._expr(e.args[0])})"
            if e.name == "vec_new":
                return f"seal_buf_new({self._expr(e.args[0])})"
            if e.name == "vec_push":
                return f"seal_buf_push(&{self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "vec_get":
                return f"seal_buf_get({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "vec_len":
                return f"seal_buf_len({self._expr(e.args[0])})"
            if e.name == "mutex_new":
                return "seal_mutex_new()"
            if e.name == "mutex_lock":
                return f"(seal_mutex_lock({self._expr(e.args[0])}), 0)"
            if e.name == "mutex_unlock":
                return f"(seal_mutex_unlock({self._expr(e.args[0])}), 0)"
            if e.name == "thread_spawn":
                # expect Name of zero-arg function
                if isinstance(e.args[0], Name):
                    return f"seal_thread_spawn((seal_thread_fn){_c_ident(e.args[0].value)})"
                return f"seal_thread_spawn((seal_thread_fn){self._expr(e.args[0])})"
            if e.name == "thread_join":
                return f"seal_thread_join({self._expr(e.args[0])})"
            if e.name == "thread_sleep_ms":
                return f"(seal_thread_sleep_ms({self._expr(e.args[0])}), 0)"
            if e.name == "str_len":
                return f"((long long)strlen({self._expr(e.args[0])}))"
            if e.name == "str_ptr":
                return f"((uint8_t*)(const char*){self._expr(e.args[0])})"
            if e.name == "file_open":
                return f"seal_file_open({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "file_read":
                return f"seal_file_read({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "file_write":
                return f"seal_file_write({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "file_close":
                return f"(seal_file_close({self._expr(e.args[0])}), 0)"
            if e.name == "file_exists":
                return f"seal_file_exists({self._expr(e.args[0])})"
            if e.name == "str_slice":
                return f"seal_str_slice({self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(e.args[2])})"
            if e.name == "str_contains":
                return f"seal_str_contains({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "str_starts_with":
                return f"seal_str_starts_with({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "str_ends_with":
                return f"seal_str_ends_with({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "str_byte":
                return f"seal_str_byte({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "str_upper":
                return f"seal_str_upper({self._expr(e.args[0])})"
            if e.name == "str_lower":
                return f"seal_str_lower({self._expr(e.args[0])})"
            if e.name == "str_trim":
                return f"seal_str_trim({self._expr(e.args[0])})"
            if e.name == "str_replace":
                return f"seal_str_replace({self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(e.args[2])})"
            if e.name == "str_format":
                ae = e.args[1]
                if isinstance(ae, Literal) and isinstance(ae.value, int):
                    return f"seal_str_format_i({self._expr(e.args[0])}, {self._expr(ae)})"
                return f"seal_str_format({self._expr(e.args[0])}, {self._expr(ae)})"
            if e.name == "try_read_to_string":
                return f"seal_try_read_to_string({self._expr(e.args[0])})"
            if e.name == "try_write_string":
                return f"seal_try_write_string({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "tcp_connect":
                return f"seal_tcp_connect({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "tcp_listen":
                return f"seal_tcp_listen({self._expr(e.args[0])})"
            if e.name == "tcp_accept":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    fd = _c_ident(a0.value + "__fd")
                else:
                    fd = self._expr(a0)
                return f"seal_tcp_accept({fd})"
            if e.name == "tcp_send":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    fd = _c_ident(a0.value + "__fd")
                else:
                    fd = self._expr(a0)
                return f"seal_tcp_send({fd}, {self._expr(e.args[1])})"
            if e.name == "tcp_recv":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    fd = _c_ident(a0.value + "__fd")
                else:
                    fd = self._expr(a0)
                return f"seal_tcp_recv({fd}, {self._expr(e.args[1])})"
            if e.name == "tcp_close":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    fd = _c_ident(a0.value + "__fd")
                else:
                    fd = self._expr(a0)
                return f"(seal_tcp_close({fd}), 0)"
            if e.name == "http_get":
                return f"seal_http_get({self._expr(e.args[0])})"
            if e.name == "time_now":
                return "seal_time_now()"
            if e.name == "time_now_ms":
                return "seal_time_now_ms()"
            if e.name == "env_get":
                return f"seal_env_get({self._expr(e.args[0])})"
            if e.name == "path_exists":
                return f"seal_path_exists({self._expr(e.args[0])})"
            if e.name == "dir_create":
                return f"seal_dir_create({self._expr(e.args[0])})"
            if e.name == "file_remove":
                return f"seal_file_remove({self._expr(e.args[0])})"
            if e.name == "env_set":
                return f"seal_env_set({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "json_get":
                return f"seal_json_get({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "json_has":
                return f"seal_json_has({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "regex_find":
                return f"seal_regex_find({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "hash_fnv":
                return f"seal_hash_fnv({self._expr(e.args[0])})"
            if e.name == "regex_match":
                return f"seal_regex_match({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "path_join":
                return f"seal_path_join({self._expr(e.args[0])}, {self._expr(e.args[1])})"
            if e.name == "args_count":
                return "seal_args_count()"
            if e.name == "args_get":
                return f"seal_args_get({self._expr(e.args[0])})"
            if e.name == "process_spawn":
                return f"seal_process_spawn({self._expr(e.args[0])})"
            if e.name == "process_wait":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    pid = _c_ident(a0.value + "__fd")
                else:
                    pid = self._expr(a0)
                return f"seal_process_wait({pid})"
            if e.name == "try_process_spawn":
                return f"seal_try_process_spawn({self._expr(e.args[0])})"
            if e.name == "try_process_wait":
                a0 = e.args[0]
                if isinstance(a0, Name) and (a0.value + "__fd") in self.local_types:
                    pid = _c_ident(a0.value + "__fd")
                else:
                    pid = self._expr(a0)
                return f"seal_try_process_wait({pid})"
            if e.name == "map_get_or":
                return f"seal_map_get_or({self._expr(e.args[0])}, {self._expr(e.args[1])}, {self._expr(e.args[2])})"
            if e.name in INTERP_ONLY_BUILTINS:
                raise SealError(
                    f"C backend: builtin {e.name}() is interpreter-only; "
                    "it has no native implementation yet. "
                    "Run with `sealc run` (interpreter) instead."
                )
            args = ", ".join(self._expr(a) for a in e.args)
            if e.name == "memcpy":
                # Seal memcpy is a builtin: copy n array ELEMENTS and
                # return n, in both backends. Checked BEFORE declared /
                # user symbols (mirroring the interpreter, where
                # builtins dispatch first); check_program also rejects
                # any memcpy declaration outright, so this ordering is
                # belt-and-braces for direct CodeGen use. Raw libc
                # memcpy is libc_memcpy (std/ffi), handled below.
                return f"seal_memcpy({args})"
            if e.name in self.funcs:
                if e.name in self.extern_names:
                    # Extern declarations name a C symbol: emit it
                    # verbatim (aliased when the Seal name differs,
                    # e.g. libc_memcpy -> memcpy), with no _C_RESERVED
                    # mangling — mangling would point at a symbol that
                    # does not exist (malloc used to become seal_malloc
                    # and fail to link).
                    return f"{self._c_extern_name(e.name)}({args})"
                return f"{self._c_fn_name(e.name)}({args})"
            # variable holding a function pointer (Int->Int assumed)
            return f"((long long(*)(long long)){_c_ident(e.name)})({args})"
        if isinstance(e, MethodCall):
            if isinstance(e.object, Name) and e.object.value in self.enums:
                raise SealError(
                    f"C backend: enum construction {e.object.value}.{e.method}(...) is not supported natively; "
                    "enums have no C representation yet. Run with `sealc run` (interpreter) instead."
                )
            # obj.method(args) → method(obj, args...)
            args = ", ".join([self._expr(e.object)] + [self._expr(a) for a in e.args])
            return f"{self._c_fn_name(e.method)}({args})"
        if isinstance(e, ArrayLit):
            elems = ", ".join(self._expr(el) for el in e.elements)
            return f"(long long[]){{ {elems} }}"
        if isinstance(e, Index):
            return f"({self._expr(e.array)})[{self._expr(e.index)}]"
        if isinstance(e, Field):
            if isinstance(e.object, Name) and e.object.value in self.enums:
                raise SealError(
                    f"C backend: enum value {e.object.value}.{e.name} is not supported natively; "
                    "enums have no C representation yet. Run with `sealc run` (interpreter) instead."
                )
            return f"({self._expr(e.object)}).{_c_ident(e.name)}"
        if isinstance(e, StructLit):
            parts = [f".{_c_ident(fname)} = {self._expr(fexpr)}" for fname, fexpr in e.fields]
            return f"(struct {_c_ident(e.name)}){{ {', '.join(parts)} }}"
        if isinstance(e, Range):
            raise SealError(
                "C backend: range values are only supported as for-loop iterables; "
                "a range cannot be used as a value natively."
            )
        raise SealError("internal: unsupported expression in C generator")

def generate_c(program: Program) -> str:
    return CGenerator(program).generate()

def generate_header(program: Program, header_guard: str = "SEAL_EXPORTS_H") -> str:
    """C header declaring exported SEAL functions for host languages."""
    lines = [
        f"/* Generated by SEAL {SEAL_VERSION} — do not edit */",
        f"#ifndef {header_guard}",
        f"#define {header_guard}",
        "#include <stdint.h>",
        "#include <stddef.h>",
        "",
        "#ifdef __cplusplus",
        'extern "C" {',
        "#endif",
        "",
    ]
    cg = CGenerator(program)
    for f in program.functions:
        if not getattr(f, "exported", False):
            continue
        ret = cg._c_type(f.return_type)
        params = ", ".join(f"{cg._c_type(p.type_name)} {_c_ident(p.name)}" for p in f.params) or "void"
        lines.append(f"{ret} {_c_ident(f.name)}({params});")
    for m in program.modules:
        for f in m.functions:
            if not getattr(f, "exported", False):
                continue
            ret = cg._c_type(f.return_type)
            params = ", ".join(f"{cg._c_type(p.type_name)} {_c_ident(p.name)}" for p in f.params) or "void"
            lines.append(f"{ret} {_c_ident(m.name + '_' + f.name)}({params});")
    lines += [
        "",
        "#ifdef __cplusplus",
        "}",
        "#endif",
        "",
        f"#endif /* {header_guard} */",
        "",
    ]
    return "\n".join(lines)

def find_c_compiler() -> str | None:
    for cand in ("gcc", "clang", "cc"):
        path = shutil.which(cand)
        if path: return path
    return None

def compile_to_native(
    program: Program,
    output_path: pathlib.Path,
    keep_c: bool = False,
    c_path: pathlib.Path | None = None,
    extra_objs: list[str] | None = None,
    link_flags: list[str] | None = None,
    emit_obj: bool = False,
    target: str = "native",
    release: bool = False,
) -> None:
    c_source = generate_c(program)
    compiler = find_c_compiler()
    if compiler is None:
        raise SealError("no C compiler found (tried gcc, clang, cc).")
    if c_path is None:
        tmp = tempfile.NamedTemporaryFile(suffix=".c", delete=False, mode="w", encoding="utf-8")
        tmp.write(c_source)
        tmp.close()
        c_file = pathlib.Path(tmp.name)
        cleanup_c = not keep_c
    else:
        c_path.write_text(c_source, encoding="utf-8")
        c_file = c_path
        cleanup_c = False
    try:
        if emit_obj:
            # linkable object file (no main required by linker yet)
            cmd = [compiler, "-O3", "-std=c11", "-Wall", "-pthread", "-c", "-o", str(output_path), str(c_file)]
        else:
            opt = "-O3" if release else "-O2"
            cmd = [compiler, opt, "-std=c11", "-Wall", "-pthread", "-o", str(output_path), str(c_file)]
            if release:
                cmd.insert(1, "-DNDEBUG")
            tgt = (target or "native").lower()
            if tgt == "windows":
                # cross via x86_64-w64-mingw32-gcc if present
                mingw = shutil.which("x86_64-w64-mingw32-gcc")
                if mingw:
                    cmd[0] = mingw
                    cmd = [c for c in cmd if c != "-pthread"]
                else:
                    print("warning: mingw not found; building native instead", file=sys.stderr)
            elif tgt == "macos":
                print("warning: macos cross-compile requires OSXCross; building native", file=sys.stderr)
            elif tgt == "linux":
                pass  # current host is linux
            if extra_objs:
                cmd.extend(extra_objs)
            if link_flags:
                cmd.extend(link_flags)
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            msg = result.stderr.strip() or result.stdout.strip() or "unknown compiler error"
            raise SealError(f"C compilation failed:\n{msg}")
    finally:
        if cleanup_c and c_file.exists():
            c_file.unlink(missing_ok=True)
