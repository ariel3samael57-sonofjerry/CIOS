#include <stdint.h>

typedef int32_t fixed_t;
#define FIXED_SHIFT 16

static inline fixed_t fixed_add(fixed_t a, fixed_t b) {
    int64_t r = (int64_t)a + b;
    if (r > INT32_MAX || r < INT32_MIN) return 0; /* guard */
    return (fixed_t)r;
}

static inline fixed_t fixed_mul(fixed_t a, fixed_t b) {
    int64_t r = ((int64_t)a * b) >> FIXED_SHIFT;
    if (r > INT32_MAX || r < INT32_MIN) return 0; /* guard */
    return (fixed_t)r;
}
