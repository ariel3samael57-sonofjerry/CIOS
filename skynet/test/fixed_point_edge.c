#include <stdio.h>
#include <stdint.h>
#include <assert.h>

/* Fixed-point: 16.16 format */
#define FP_SHIFT 16
#define FP_ONE (1 << FP_SHIFT)

static int32_t fp_mul(int32_t a, int32_t b) {
    return (int32_t)(((int64_t)a * b) >> FP_SHIFT);
}

static int32_t fp_div(int32_t a, int32_t b) {
    if (b == 0) return 0;
    return (int32_t)(((int64_t)a << FP_SHIFT) / b);
}

static int32_t fp_add(int32_t a, int32_t b) {
    return a + b;
}

static int32_t fp_sub(int32_t a, int32_t b) {
    return a - b;
}

int main(void) {
    /* Edge case: zero */
    assert(fp_mul(0, FP_ONE) == 0);
    assert(fp_div(0, FP_ONE) == 0);

    /* Edge case: one */
    assert(fp_mul(FP_ONE, FP_ONE) == FP_ONE);
    assert(fp_div(FP_ONE, FP_ONE) == FP_ONE);

    /* Edge case: negative */
    assert(fp_mul(-FP_ONE, FP_ONE) == -FP_ONE);
    assert(fp_div(-FP_ONE, FP_ONE) == -FP_ONE);

    /* Edge case: overflow guard (simplified) */
    assert(fp_add(FP_ONE, FP_ONE) == (2 * FP_ONE));
    assert(fp_sub(FP_ONE, FP_ONE) == 0);

    /* Edge case: division by zero */
    assert(fp_div(FP_ONE, 0) == 0);

    printf("PASS: fixed_point_edge\n");
    return 0;
}
