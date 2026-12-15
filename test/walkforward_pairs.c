#include <stdint.h>
int walkforward_meanrev_pairs(const double *prices, size_t n, double *pnl) {
    if (!prices || n < 2 || !pnl) return -1;
    double mean = 0.0, sum = 0.0;
    for (size_t i = 0; i < n; ++i) sum += prices[i];
    mean = sum / n;
    *pnl = 0.0;
    for (size_t i = 1; i < n; ++i) {
        double dev = prices[i] - mean;
        if (dev < -0.5) *pnl += (prices[i+1] - prices[i]);
        else if (dev > 0.5) *pnl -= (prices[i+1] - prices[i]);
    }
    return 0;
}
