#include <stdint.h>

static double rolling_alpha(double ret, double bench, double beta) {
    return ret - (0.0 + beta * bench);
}

static double rolling_beta(double cov, double var_bench) {
    return (var_bench > 0.0) ? cov / var_bench : 0.0;
}

int paper_bench_compare(double *rets, double *bench, size_t n,
                        double *alpha, double *beta) {
    if (!rets || !bench || n < 2) return -1;
    double cov = 0.0, var = 0.0, mret = 0.0, mbench = 0.0;
    for (size_t i = 0; i < n; i++) { mret += rets[i]; mbench += bench[i]; }
    mret /= n; mbench /= n;
    for (size_t i = 0; i < n; i++) {
        double dr = rets[i] - mret, db = bench[i] - mbench;
        cov += dr * db; var += db * db;
    }
    *beta = rolling_beta(cov / n, var / n);
    *alpha = rolling_alpha(mret, mbench, *beta);
    return 0;
}
