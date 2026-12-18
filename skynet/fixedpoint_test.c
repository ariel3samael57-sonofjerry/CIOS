#include <stdint.h>

typedef int32_t fixed_t;
#define FIXED_SHIFT 16

static inline fixed_t fixed_add(fixed_t a, fixed_t b) {
    return a + b;
}

static inline fixed_t fixed_mul(fixed_t a, fixed_t b) {
    return (int32_t)(((int64_t)a * b) >> FIXED_SHIFT);
}

int main(void) {
    fixed_t a = 1 << FIXED_SHIFT;
    fixed_t b = 2 << FIXED_SHIFT;
    if (fixed_add(a, b) != (3 << FIXED_SHIFT)) return 1;
    if (fixed_mul(a, b) != (2 << FIXED_SHIFT)) return 1;
    return 0;
}
