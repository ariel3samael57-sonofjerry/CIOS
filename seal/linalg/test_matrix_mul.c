#include <stdio.h>
#include <math.h>
#include "matrix_mul.h"

static int test_2x2(void) {
    double a_data[4] = {1.0, 2.0, 3.0, 4.0};
    double b_data[4] = {5.0, 6.0, 7.0, 8.0};
    double out[4] = {0.0};

    seal_matrix_t a = {2, 2, a_data};
    seal_matrix_t b = {2, 2, b_data};

    if (seal_matrix_mul(&a, &b, out, 2, 2) != 0) return 1;

    double expected[4] = {19.0, 22.0, 43.0, 50.0};
    for (int i = 0; i < 4; i++) {
        if (fabs(out[i] - expected[i]) > 1e-9) return 1;
    }
    return 0;
}

static int test_dim_mismatch(void) {
    double a_data[4] = {1.0, 2.0, 3.0, 4.0};
    double b_data[4] = {5.0, 6.0, 7.0, 8.0};
    double out[4] = {0.0};

    seal_matrix_t a = {2, 2, a_data};
    seal_matrix_t b = {3, 2, b_data}; // cols=2, rows=3 -> mismatch with a.cols=2? No, a.cols=2, b.rows=3. Mismatch.

    if (seal_matrix_mul(&a, &b, out, 2, 2) == 0) return 1;
    return 0;
}

int main(void) {
    if (test_2x2() != 0) {
        printf("FAIL: 2x2 multiply\n");
        return 1;
    }
    if (test_dim_mismatch() != 0) {
        printf("FAIL: dim mismatch\n");
        return 1;
    }
    printf("PASS\n");
    return 0;
}
