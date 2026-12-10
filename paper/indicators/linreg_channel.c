#include <stddef.h>

void linreg_channel(const double *x, const double *y, size_t n,
                    double *slope, double *intercept, double *upper, double *lower) {
    if (n < 2) return;
    double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (size_t i = 0; i < n; i++) {
        sumx += x[i];
        sumy += y[i];
        sumxy += x[i] * y[i];
        sumx2 += x[i] * x[i];
    }
    double denom = n * sumx2 - sumx * sumx;
    if (denom == 0) return;
    *slope = (n * sumxy - sumx * sumy) / denom;
    *intercept = (sumy - *slope * sumx) / n;
    *upper = *intercept + *slope * x[n-1] + 1.0;
    *lower = *intercept + *slope * x[n-1] - 1.0;
}
