#include "indicators.h"

double cci(const double *tp, const double *sma, const double *md, size_t n) {
    if (!tp || !sma || !md || n == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double dev = tp[i] - sma[i];
        if (dev < 0) dev = -dev;
        sum += dev;
    }
    double mean_dev = sum / n;
    if (mean_dev == 0.0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * mean_dev);
}
