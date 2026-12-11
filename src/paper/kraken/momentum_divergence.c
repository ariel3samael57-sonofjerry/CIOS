#include <stdbool.h>

bool kraken_rsi_divergence(const double *prices, int n, double *rsi_out) {
    if (n < 15) return false;
    double avg_gain = 0, avg_loss = 0;
    for (int i = 1; i < 15; i++) {
        double d = prices[i] - prices[i-1];
        if (d > 0) avg_gain += d; else avg_loss -= d;
    }
    double rs = avg_gain / (avg_loss ? avg_loss : 1);
    *rsi_out = 100 - 100 / (1 + rs);
    return (*rsi_out > 70) || (*rsi_out < 30);
}
