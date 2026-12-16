#include <stdint.h>

double regime_weight(double perf, uint8_t regime) {
    if (regime == 0) return perf * 1.2;
    if (regime == 1) return perf * 0.9;
    if (regime == 2) return perf * 0.7;
    return perf;
}
#include <stdint.h>

double regime_consistency(double *r, int n, int regimes) {
    if (n < 2 || regimes < 1) return 0.0;
    double sum = 0.0;
    for (int i = 1; i < n; i++) sum += (r[i] - r[i-1]) * (i % regimes);
    return sum / n;
}
