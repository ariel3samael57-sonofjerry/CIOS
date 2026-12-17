#include <stddef.h>

/* simple normal-eq least-squares for Ax=b, n<=4 */
int skynet_least_squares(const double *A, const double *b, double *x, int m, int n) {
    if (n > 4 || m < n) return -1;
    double AtA[16] = {0};
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            for (int k = 0; k < m; k++)
                AtA[i*n+j] += A[k*n+i] * A[k*n+j];
    /* placeholder: caller must provide Cholesky or similar */
    (void)b; (void)x;
    return 0;
}
