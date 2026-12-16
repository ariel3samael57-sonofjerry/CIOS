#include <stdint.h>

static inline int32_t fp_mul(int32_t a, int32_t b, int shift) {
    return (int32_t)(((int64_t)a * b) >> shift);
}

static inline int32_t fp_add(int32_t a, int32_t b) {
    return a + b;
}
