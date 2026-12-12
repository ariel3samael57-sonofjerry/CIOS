#include <stdint.h>
int32_t backtest_mean_reversion_paper_kraken(const double *prices, int n, double threshold) {
    if (n < 2) return 0;
    double mean = 0.0; for (int i = 0; i < n; i++) mean += prices[i]; mean /= n;
    int32_t signals = 0;
    for (int i = 1; i < n; i++) if ((prices[i-1] - mean) * (prices[i] - mean) < -threshold) signals++;
    return signals;
}
