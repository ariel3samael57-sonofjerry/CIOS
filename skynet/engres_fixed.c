#include "skynet.h"

typedef int64_t fixed_t;

static inline fixed_t fixed_mul(fixed_t a, fixed_t b, int shift) {
    return (fixed_t)(((int128_t)a * b) >> shift);
}

static inline fixed_t fixed_add(fixed_t a, fixed_t b) {
    return a + b;
}
