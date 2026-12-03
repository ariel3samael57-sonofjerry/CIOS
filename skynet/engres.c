#include <stdint.h>

typedef int64_t engres_t;

static inline engres_t engres_from_int(int v) {
    return (engres_t)v << 32;
}

static inline engres_t engres_add(engres_t a, engres_t b) {
    return a + b;
}

static inline int engres_to_int(engres_t v) {
    return (int)(v >> 32);
}
