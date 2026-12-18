#include <stdbool.h>

bool rsi_divergence(double *prices, double *rsi, size_t n) {
    if (n < 3) return false;
    bool price_low = prices[n-1] < prices[n-2] && prices[n-2] < prices[n-3];
    bool rsi_high = rsi[n-1] > rsi[n-2] && rsi[n-2] > rsi[n-3];
    bool price_high = prices[n-1] > prices[n-2] && prices[n-2] > prices[n-3];
    bool rsi_low = rsi[n-1] < rsi[n-2] && rsi[n-2] < rsi[n-3];
    return (price_low && rsi_high) || (price_high && rsi_low);
}
#include <math.h>

static double rsi_divergence_score(const double *closes, int n) {
    if (n < 14) return 0.0;
    double sum_gain = 0.0, sum_loss = 0.0;
    for (int i = 1; i < 15; ++i) {
        double d = closes[i] - closes[i-1];
        if (d > 0) sum_gain += d; else sum_loss -= d;
    }
    double rs = sum_gain / (sum_loss + 1e-9);
    double rsi = 100.0 - 100.0 / (1.0 + rs);
    return (rsi < 30.0 || rsi > 70.0) ? 1.0 : 0.0;
}
