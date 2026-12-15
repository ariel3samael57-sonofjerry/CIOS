#ifndef SEAL_FIXED_H
#define SEAL_FIXED_H
#include <stdint.h>
typedef int32_t fixed_t;
static inline fixed_t fixed_add(fixed_t a, fixed_t b) {
    if ((b > 0 && a > INT32_MAX - b) || (b < 0 && a < INT32_MIN - b)) return 0;
    return a + b;
}
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) {
    int64_t r = (int64_t)a * b;
    if (r > INT32_MAX || r < INT32_MIN) return 0;
    return (fixed_t)r;
}
#endif
