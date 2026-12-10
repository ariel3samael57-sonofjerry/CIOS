#include <math.h>
static double tail_dep(double *x, double *y, int n, double q) {
    int c = 0, t = 0;
    for (int i = 0; i < n; i++) {
        if (x[i] <= q && y[i] <= q) c++;
        if (x[i] <= q) t++;
    }
    return t ? (double)c / t : 0.0;
}
void tail_matrix(double **rets, double *q, int n, int m, double **out) {
    for (int i = 0; i < m; i++)
        for (int j = 0; j < m; j++)
            out[i][j] = (i == j) ? 1.0 : tail_dep(rets[i], rets[j], n, q[i]);
}
