#include <stdint.h>
typedef int32_t fixed_t;
#define FP_SHIFT 16
static inline fixed_t fp_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fp_mul(fixed_t a, fixed_t b) {
    return (fixed_t)(((int64_t)a * b) >> FP_SHIFT);
}
