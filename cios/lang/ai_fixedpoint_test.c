#include <stdio.h>
#include <stdint.h>
#include <assert.h>

#define FP_SHIFT 16
#define FP_ONE (1 << FP_SHIFT)

static int32_t fp_add(int32_t a, int32_t b) {
    return a + b;
}

static int32_t fp_mul(int32_t a, int32_t b) {
    return (int32_t)(((int64_t)a * b) >> FP_SHIFT);
}

static int32_t fp_div(int32_t a, int32_t b) {
    if (b == 0) return 0;
    return (int32_t)(((int64_t)a << FP_SHIFT) / b);
}

static int32_t fp_from_int(int32_t v) {
    return v << FP_SHIFT;
}

static int32_t fp_to_int(int32_t v) {
    return v >> FP_SHIFT;
}

int main(void) {
    assert(fp_add(fp_from_int(1), fp_from_int(2)) == fp_from_int(3));
    assert(fp_mul(fp_from_int(3), fp_from_int(4)) == fp_from_int(12));
    assert(fp_div(fp_from_int(10), fp_from_int(2)) == fp_from_int(5));
    assert(fp_div(fp_from_int(1), fp_from_int(3)) == (FP_ONE / 3));
    assert(fp_to_int(fp_from_int(42)) == 42);
    assert(fp_add(fp_from_int(-1), fp_from_int(1)) == 0);
    assert(fp_mul(fp_from_int(-2), fp_from_int(3)) == fp_from_int(-6));
    assert(fp_div(fp_from_int(-10), fp_from_int(2)) == fp_from_int(-5));
    assert(fp_div(fp_from_int(1), 0) == 0);
    
    printf("AI fixed-point arithmetic tests passed\n");
    return 0;
}
