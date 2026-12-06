#include <stdio.h>
#include <math.h>

static int solve_2x2(double a[4], double b[2], double x[2]) {
    double det = a[0] * a[3] - a[1] * a[2];
    if (fabs(det) < 1e-12) return -1;
    x[0] = (b[0] * a[3] - b[1] * a[2]) / det;
    x[1] = (a[0] * b[1] - a[1] * b[0]) / det;
    return 0;
}

int main(void) {
    double a[4] = {2.0, 1.0, 1.0, 3.0};
    double b[2] = {4.0, 5.0};
    double x[2];

    if (solve_2x2(a, b, x) != 0) {
        fprintf(stderr, "solver failed\n");
        return 1;
    }

    if (fabs(x[0] - 1.0) > 1e-9 || fabs(x[1] - 1.0) > 1e-9) {
        fprintf(stderr, "incorrect solution: x0=%f x1=%f\n", x[0], x[1]);
        return 1;
    }

    double a2[4] = {1.0, 2.0, 2.0, 4.0};
    double b2[2] = {3.0, 6.0};
    double x2[2];

    if (solve_2x2(a2, b2, x2) != -1) {
        fprintf(stderr, "singular matrix not detected\n");
        return 1;
    }

    printf("PASS\n");
    return 0;
}
