#include <stdint.h>

int regime_filter_backtest(const double *prices, size_t n, double threshold) {
    if (!prices || n < 2) return 0;
    double mean = 0.0;
    for (size_t i = 0; i < n; i++) mean += prices[i];
    mean /= n;
    int count = 0;
    for (size_t i = 0; i < n; i++)
        if (prices[i] < mean - threshold || prices[i] > mean + threshold) count++;
    return count;
}
#include <stdint.h>

static int32_t mean_rev_backtest(const int32_t *prices, int32_t n, int32_t window) {
    if (n < window) return 0;
    int64_t sum = 0;
    for (int32_t i = 0; i < window; i++) sum += prices[i];
    int32_t pos = 0;
    for (int32_t i = window; i < n; i++) {
        int32_t mean = (int32_t)(sum / window);
        if (prices[i] < mean - 100 && pos <= 0) pos = 1;
        else if (prices[i] > mean + 100 && pos >= 0) pos = -1;
        sum -= prices[i - window];
        sum += prices[i];
    }
    return pos;
}

double paper_mean_reversion(double *spreads, int n) {
    if (!spreads || n < 2) return 0.0;
    double mean = 0.0;
    for (int i = 0; i < n; i++) mean += spreads[i];
    return (spreads[n-1] - (mean / n)) * -1.0;
}
