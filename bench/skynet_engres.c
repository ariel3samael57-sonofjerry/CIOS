#include <stdint.h>

static void mat_mul(const double *a, const double *b, double *c, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            double s = 0.0;
            for (int k = 0; k < n; k++) s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s;
        }
}

int engres_bench(void) {
    static double a[4] = {1,2,3,4}, b[4] = {5,6,7,8}, c[4];
    mat_mul(a, b, c, 2);
    return (int)(c[0] + c[3]);
}
