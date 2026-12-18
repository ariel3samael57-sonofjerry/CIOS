#include <stdint.h>

typedef int32_t fixed_t;
#define FIXED_SHIFT 16

static fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static fixed_t fixed_mul(fixed_t a, fixed_t b) {
    return (int32_t)(((int64_t)a * b) >> FIXED_SHIFT);
}

fixed_t skynet_calc(fixed_t x, fixed_t y, int op) {
    if (op == 0) return fixed_add(x, y);
    if (op == 1) return fixed_mul(x, y);
    return 0;
}
