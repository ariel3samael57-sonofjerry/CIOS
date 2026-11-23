// Minimal native stdlib shim for Reptilian v0.8.
//
// These are called by Cranelift-generated code. They are the C
// equivalent of the interpreter's builtins. Everything is
// `extern "C"` with fixed layouts.

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    const char *ptr;
    int64_t     len;
} ReptStr;

// print for various types.
void rept_print_i64(int64_t v)              { printf("%ld\n", v); }
void rept_print_f64(double  v)              { printf("%f\n", v); }
void rept_print_bool(int8_t v)              { printf("%s\n", v ? "true" : "false"); }
void rept_print_str(ReptStr s)              { fwrite(s.ptr, 1, s.len, stdout); printf("\n"); }

// Length of a string in characters (Unicode code points), matching
// the interpreter's `length` (which counts chars, not bytes).
// Continuation bytes (10xxxxxx) do not count.
int64_t rept_str_len(ReptStr s) {
    int64_t n = 0;
    for (int64_t i = 0; i < s.len; i++) {
        if (((unsigned char)s.ptr[i] & 0xC0) != 0x80) n++;
    }
    return n;
}

// String equality (byte comparison).
int8_t rept_str_eq(ReptStr a, ReptStr b) {
    if (a.len != b.len) return 0;
    return memcmp(a.ptr, b.ptr, (size_t)a.len) == 0;
}

// Concatenation. Allocates a fresh buffer via malloc.
ReptStr rept_str_concat(ReptStr a, ReptStr b) {
    int64_t total = a.len + b.len;
    char *buf = (char *)malloc(total);
    if (!buf) { abort(); }
    memcpy(buf, a.ptr, a.len);
    memcpy(buf + a.len, b.ptr, b.len);
    ReptStr r = { buf, total };
    return r;
}

// Int -> Str. Allocates.
ReptStr rept_int_to_str(int64_t v) {
    char tmp[32];
    int n = snprintf(tmp, sizeof(tmp), "%ld", v);
    char *buf = (char *)malloc(n);
    if (!buf) { abort(); }
    memcpy(buf, tmp, n);
    ReptStr r = { buf, n };
    return r;
}

// Float -> Str. Allocates. Matches rept_print_f64's "%f" format.
ReptStr rept_float_to_str(double v) {
    char tmp[64];
    int n = snprintf(tmp, sizeof(tmp), "%f", v);
    char *buf = (char *)malloc(n);
    if (!buf) { abort(); }
    memcpy(buf, tmp, n);
    ReptStr r = { buf, n };
    return r;
}

// Bool -> Str. Returns a static string (never freed).
ReptStr rept_bool_to_str(int8_t v) {
    if (v) { ReptStr r = { "true", 4 }; return r; }
    ReptStr r = { "false", 5 };
    return r;
}

// Manual memory. These are what `manual { alloc(n) }` compiles to.
void *rept_alloc(int64_t n) {
    void *p = malloc((size_t)n);
    if (!p) { abort(); }
    return p;
}

void rept_free(void *p) {
    free(p);
}