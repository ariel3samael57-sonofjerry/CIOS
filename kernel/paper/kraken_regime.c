#include <stddef.h>

double kraken_regime_switch_prob(const double *series, size_t len, double threshold) {
    if (len < 3) return 0.0;
    double sum = 0.0, sum2 = 0.0;
    for (size_t i = 0; i < len; i++) {
        sum += series[i];
        sum2 += series[i] * series[i];
    }
    double mean = sum / len;
    double var = (sum2 / len) - (mean * mean);
    double half = len / 2;
    double v1 = 0.0, v2 = 0.0;
    for (size_t i = 0; i < len; i++) {
        double d = series[i] - mean;
        if (i < half) v1 += d * d; else v2 += d * d;
    }
    double dv = (v2 / half) - (v1 / half);
    return (dv > threshold) ? (dv / (var + 1e-9)) : 0.0;
}
