#include <stdint.h>

/* equity curve smoothness: variance of delta^2 returns (lower=better) */
double kraken_smoothness(const double *equity, uint32_t n) {
    if (n < 3) return 0.0;
    double sum = 0.0, sum2 = 0.0;
    uint32_t m = n - 2;
    for (uint32_t i = 0; i < m; i++) {
        double d1 = equity[i+1] - equity[i];
        double d2 = equity[i+2] - equity[i+1];
        double dd = d2 - d1;
        sum += dd;
        sum2 += dd * dd;
    }
    double mean = sum / m;
    return (sum2 / m) - (mean * mean);
}
