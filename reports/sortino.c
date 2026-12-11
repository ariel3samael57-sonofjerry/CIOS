#include <math.h>

double sortino_adjusted_return(const double *rets, int n, double target) {
    if (n <= 0) return 0.0;
    double sum = 0.0, dsum = 0.0;
    for (int i = 0; i < n; i++) {
        sum += rets[i];
        double d = rets[i] - target;
        if (d < 0.0) dsum += d * d;
    }
    double mean = sum / n;
    double ddev = sqrt(dsum / n);
    if (ddev == 0.0) return 0.0;
    return (mean - target) / ddev;
}
