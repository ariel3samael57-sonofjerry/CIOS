#include <stdio.h>
#include <math.h>
#include "seal/num/matrix.h"

static int test_solve_2x2(void) {
    double a[2][2] = {{4.0, 1.0}, {1.0, 3.0}};
    double b[2] = {1.0, 2.0};
    double x[2];
    int rc = seal_matrix_solve(a, b, x, 2);
    if (rc != 0) return 1;
    if (fabs(x[0] - 0.2) > 1e-9) return 1;
    if (fabs(x[1] - 0.6) > 1e-9) return 1;
    return 0;
}

static int test_solve_3x3(void) {
    double a[3][3] = {{2.0, 1.0, 1.0}, {4.0, 3.0, 3.0}, {8.0, 7.0, 9.0}};
    double b[3] = {1.0, 1.0, 1.0};
    double x[3];
    int rc = seal_matrix_solve(a, b, x, 3);
    if (rc != 0) return 1;
    if (fabs(x[0] - 0.5) > 1e-9) return 1;
    if (fabs(x[1] - 0.0) > 1e-9) return 1;
    if (fabs(x[2] - 0.0) > 1e-9) return 1;
    return 0;
}

static int test_singular(void) {
    double a[2][2] = {{1.0, 2.0}, {2.0, 4.0}};
    double b[2] = {1.0, 2.0};
    double x[2];
    int rc = seal_matrix_solve(a, b, x, 2);
    if (rc != -1) return 1;
    return 0;
}

int main(void) {
    int failures = 0;
    failures += test_solve_2x2();
    failures += test_solve_3x3();
    failures += test_singular();
    if (failures == 0) {
        printf("PASS\n");
        return 0;
    }
    printf("FAIL: %d tests failed\n", failures);
    return 1;
}
