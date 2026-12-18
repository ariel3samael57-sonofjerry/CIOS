#include <stdint.h>

typedef int32_t fp_t;
#define FP_SHIFT 16

fp_t fp_add(fp_t a, fp_t b) { return a + b; }
fp_t fp_sub(fp_t a, fp_t b) { return a - b; }
fp_t fp_mul(fp_t a, fp_t b) {
    int64_t r = (int64_t)a * b;
    return (fp_t)(r >> FP_SHIFT);
}
#include <stdint.h>

typedef int32_t fp_t;
#define FP_FRAC 16

static inline fp_t fp_add(fp_t a, fp_t b) { return a + b; }
static inline fp_t fp_sub(fp_t a, fp_t b) { return a - b; }
static inline fp_t fp_mul(fp_t a, fp_t b) {
    return (int32_t)(((int64_t)a * b) >> FP_FRAC);
}
#include <stdint.h>
typedef int32_t fixed_t;
typedef int32_t fixed_t;
#define FIXED_SHIFT 16

static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_sub(fixed_t a, fixed_t b) { return a - b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) {
    return (fixed_t)(((int64_t)a * b) >> FIXED_SHIFT);
}

#define FIXED_SHIFT 16
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_sub(fixed_t a, fixed_t b) { return a - b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) {
    return (fixed_t)(((int64_t)a * b) >> FIXED_SHIFT);
}
