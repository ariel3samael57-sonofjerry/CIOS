#include <stdio.h>
#include <math.h>

static int mat_inv_2x2(double a, double b, double c, double d,
                       double *out) {
    double det = a * d - b * c;
    if (fabs(det) < 1e-12) return -1;
    double inv_det = 1.0 / det;
    out[0] = d * inv_det;
    out[1] = -b * inv_det;
    out[2] = -c * inv_det;
    out[3] = a * inv_det;
    return 0;
}

static int test_2x2_identity(void) {
    double m[4] = {1.0, 0.0, 0.0, 1.0};
    double inv[4];
    if (mat_inv_2x2(m[0], m[1], m[2], m[3], inv) != 0) return 1;
    if (fabs(inv[0] - 1.0) > 1e-9 || fabs(inv[1] - 0.0) > 1e-9 ||
        fabs(inv[2] - 0.0) > 1e-9 || fabs(inv[3] - 1.0) > 1e-9) return 1;
    return 0;
}

static int test_2x2_singular(void) {
    double m[4] = {1.0, 2.0, 2.0, 4.0};
    double inv[4];
    if (mat_inv_2x2(m[0], m[1], m[2], m[3], inv) == 0) return 1;
    return 0;
}

int main(void) {
    int failures = 0;
    if (test_2x2_identity() != 0) {
        printf("FAIL: test_2x2_identity\n");
        failures++;
    }
    if (test_2x2_singular() != 0) {
        printf("FAIL: test_2x2_singular\n");
        failures++;
    }
    if (failures == 0) {
        printf("PASS: all linalg invert tests\n");
        return 0;
    }
    return 1;
}
