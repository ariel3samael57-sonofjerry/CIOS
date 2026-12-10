#include <math.h>

void lr_channel(const double *x, const double *y, int n, double *slope, double *intercept, double *upper, double *lower) {
    double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (int i = 0; i < n; i++) {
        sumx += x[i];
        sumy += y[i];
        sumxy += x[i] * y[i];
        sumx2 += x[i] * x[i];
    }
    double denom = n * sumx2 - sumx * sumx;
    *slope = (n * sumxy - sumx * sumy) / denom;
    *intercept = (sumy - *slope * sumx) / n;
    double std = 0;
    for (int i = 0; i < n; i++) {
        double pred = *slope * x[i] + *intercept;
        std += (y[i] - pred) * (y[i] - pred);
    }
    std = sqrt(std / n);
    *upper = *slope * x[n-1] + *intercept + 2 * std;
    *lower = *slope * x[n-1] + *intercept - 2 * std;
}
