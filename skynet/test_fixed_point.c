#include <stdio.h>
#include <stdint.h>
#include <assert.h>

#define FP_SHIFT 16
#define FP_ONE (1 << FP_SHIFT)

static inline int32_t fp_add(int32_t a, int32_t b) {
    return a + b;
}

static inline int32_t fp_sub(int32_t a, int32_t b) {
    return a - b;
}

static inline int32_t fp_mul(int32_t a, int32_t b) {
    return (int32_t)(((int64_t)a * b) >> FP_SHIFT);
}

static inline int32_t fp_div(int32_t a, int32_t b) {
    if (b == 0) return 0;
    return (int32_t)(((int64_t)a << FP_SHIFT) / b);
}

static inline int32_t fp_from_int(int32_t v) {
    return v << FP_SHIFT;
}

static inline int32_t fp_to_int(int32_t v) {
    return v >> FP_SHIFT;
}

int main(void) {
    int32_t a = fp_from_int(2);
    int32_t b = fp_from_int(3);
    
    assert(fp_add(a, b) == fp_from_int(5));
    assert(fp_sub(b, a) == fp_from_int(1));
    assert(fp_mul(a, b) == fp_from_int(6));
    assert(fp_div(b, a) == fp_from_int(1));
    
    int32_t half = fp_from_int(1) / 2;
    assert(fp_add(half, half) == fp_from_int(1));
    
    int32_t neg = fp_from_int(-4);
    assert(fp_mul(neg, a) == fp_from_int(-8));
    
    assert(fp_to_int(fp_from_int(42)) == 42);
    assert(fp_to_int(fp_from_int(-42)) == -42);
    
    printf("All fixed-point tests passed.\n");
    return 0;
}
