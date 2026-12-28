#include <stdio.h>
#include <math.h>
#include "linalg.h"

static int failures = 0;

static void check(const char *name, int cond) {
    if (!cond) {
        printf("FAIL: %s\n", name);
        failures++;
    } else {
        printf("PASS: %s\n", name);
    }
}

static int approx(double a, double b, double eps) {
    return fabs(a - b) < eps;
}

int main(void) {
    double a[4] = {1.0, 2.0, 3.0, 4.0};
    double b[4] = {5.0, 6.0, 7.0, 8.0};
    double c[4] = {0.0, 0.0, 0.0, 0.0};
    double dot = 0.0;
    double norm = 0.0;

    /* Test vector addition */
    linalg_vec_add(a, b, c, 4);
    check("vec_add[0]", approx(c[0], 6.0, 1e-9));
    check("vec_add[1]", approx(c[1], 8.0, 1e-9));
    check("vec_add[2]", approx(c[2], 10.0, 1e-9));
    check("vec_add[3]", approx(c[3], 12.0, 1e-9));

    /* Test dot product */
    dot = linalg_dot(a, b, 4);
    check("dot", approx(dot, 70.0, 1e-9));

    /* Test norm */
    norm = linalg_norm(a, 4);
    check("norm", approx(norm, sqrt(30.0), 1e-9));

    /* Test scalar multiply */
    double d[4] = {0.0, 0.0, 0.0, 0.0};
    linalg_scalar_mul(a, 2.0, d, 4);
    check("scalar_mul[0]", approx(d[0], 2.0, 1e-9));
    check("scalar_mul[1]", approx(d[1], 4.0, 1e-9));
    check("scalar_mul[2]", approx(d[2], 6.0, 1e-9));
    check("scalar_mul[3]", approx(d[3], 8.0, 1e-9));

    /* Test matrix-vector multiply (2x2) */
    double m[4] = {1.0, 2.0, 3.0, 4.0}; /* row-major 2x2 */
    double v[2] = {1.0, 1.0};
    double mv[2] = {0.0, 0.0};
    linalg_mat_vec_mul(m, v, mv, 2, 2);
    check("mat_vec_mul[0]", approx(mv[0], 3.0, 1e-9));
    check("mat_vec_mul[1]", approx(mv[1], 7.0, 1e-9));

    if (failures > 0) {
        printf("%d test(s) failed\n", failures);
        return 1;
    }
    printf("All tests passed\n");
    return 0;
}
