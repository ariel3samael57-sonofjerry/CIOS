#include <stdio.h>
#include <math.h>

int gauss_solve(double a[3][3], double b[3], double x[3]) {
    int i, j, k;
    for (k = 0; k < 3; k++) {
        int pivot = k;
        for (i = k + 1; i < 3; i++) {
            if (fabs(a[i][k]) > fabs(a[pivot][k])) pivot = i;
        }
        if (fabs(a[pivot][k]) < 1e-12) return -1;
        if (pivot != k) {
            for (j = 0; j < 3; j++) {
                double tmp = a[k][j];
                a[k][j] = a[pivot][j];
                a[pivot][j] = tmp;
            }
            double tb = b[k];
            b[k] = b[pivot];
            b[pivot] = tb;
        }
        for (i = k + 1; i < 3; i++) {
            double factor = a[i][k] / a[k][k];
            for (j = k; j < 3; j++) {
                a[i][j] -= factor * a[k][j];
            }
            b[i] -= factor * b[k];
        }
    }
    for (i = 2; i >= 0; i--) {
        x[i] = b[i];
        for (j = i + 1; j < 3; j++) {
            x[i] -= a[i][j] * x[j];
        }
        x[i] /= a[i][i];
    }
    return 0;
}

int main(void) {
    double a[3][3] = {{2, 1, 1}, {4, -3, -1}, {2, 1, 0}};
    double b[3] = {8, -11, -5};
    double x[3];
    if (gauss_solve(a, b, x) != 0) return 1;
    if (fabs(x[0] - 2.0) > 1e-9 || fabs(x[1] - 3.0) > 1e-9 || fabs(x[2] - -1.0) > 1e-9) return 1;
    return 0;
}
