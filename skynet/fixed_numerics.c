#include <stdint.h>

typedef int64_t q32_32;

static inline q32_32 q32_32_add(q32_32 a, q32_32 b) {
    return a + b;
}

static inline q32_32 q32_32_mul(q32_32 a, q32_32 b) {
    return (int64_t)(((int128_t)a * b) >> 32);
}
