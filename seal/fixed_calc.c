#include <stdint.h>

typedef int32_t fixed_t;
#define FP_SHIFT 16

static fixed_t fp_add(fixed_t a, fixed_t b) { return a + b; }
static fixed_t fp_mul(fixed_t a, fixed_t b) { return (fixed_t)(((int64_t)a * b) >> FP_SHIFT); }

int calc_run(void) {
    fixed_t x = 0x10000, y = 0x20000;
    return (int)(fp_add(fp_mul(x, y), y) >> FP_SHIFT);
}
