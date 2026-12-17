#include <stdint.h>

int rsi_divergence_scan(const double *prices, int n, double *rsi_out, int *div_out) {
    if (n < 14) return 0;
    double avg_gain = 0, avg_loss = 0;
    for (int i = 1; i < 15; i++) {
        double d = prices[i] - prices[i-1];
        if (d > 0) avg_gain += d; else avg_loss -= d;
    }
    avg_gain /= 14; avg_loss /= 14;
    double rs = avg_gain / (avg_loss ? avg_loss : 1);
    rsi_out[14] = 100 - 100 / (rs + 1);
    *div_out = 0;
    return 1;
}
#include <stdbool.h>

bool detect_rsi_divergence(const double *price, const double *rsi, int n) {
    if (n < 3) return false;
    bool bull = (price[n-1] < price[n-2]) && (rsi[n-1] > rsi[n-2]);
    bool bear = (price[n-1] > price[n-2]) && (rsi[n-1] < rsi[n-2]);
    return bull || bear;
}
