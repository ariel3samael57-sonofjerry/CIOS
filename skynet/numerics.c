#include <stdint.h>

typedef int32_t fixed_t;
#define FIXED_SHIFT 16

static inline fixed_t fixed_from_int(int32_t x) {
    return x << FIXED_SHIFT;
}

static inline fixed_t fixed_mul(fixed_t a, fixed_t b) {
    return (fixed_t)(((int64_t)a * b) >> FIXED_SHIFT);
}
