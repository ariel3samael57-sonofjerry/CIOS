#include <stddef.h>

double cios_rolling_beta(const double *x, const double *y, size_t n, size_t win) {
    if (n < 2 || win < 2 || win > n) return 0.0;
    double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (size_t i = n - win; i < n; ++i) {
        sumx += x[i];
        sumy += y[i];
        sumxy += x[i] * y[i];
        sumx2 += x[i] * x[i];
    }
    double cov = (sumxy - sumx * sumy / win);
    double var = (sumx2 - sumx * sumx / win);
    return var > 0 ? cov / var : 0.0;
}

double cios_rolling_beta(const double *a, const double *m, size_t n, size_t w) {
    if (n < w || w < 2) return 0.0;
    double sum_a = 0.0, sum_m = 0.0, sum_am = 0.0, sum_mm = 0.0;
    for (size_t i = n - w; i < n; ++i) {
        sum_a += a[i];
        sum_m += m[i];
        sum_am += a[i] * m[i];
        sum_mm += m[i] * m[i];
    }
    double cov = (sum_am - sum_a * sum_m / w) / (w - 1);
    double var = (sum_mm - sum_m * sum_m / w) / (w - 1);
    return var > 0.0 ? cov / var : 0.0;
}
