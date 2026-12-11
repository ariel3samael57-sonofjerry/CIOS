#include <stdint.h>

static double rsi_step(double *prices, int len, int period) {
    if (len < period + 1) return 50.0;
    double gain = 0.0, loss = 0.0;
    for (int i = 1; i <= period; i++) {
        double d = prices[i] - prices[i-1];
        if (d > 0) gain += d; else loss -= d;
    }
    double rs = gain / (loss > 0 ? loss : 1e-9);
    return 100.0 - 100.0 / (1.0 + rs);
}

double stoch_rsi(double *prices, int len, int rsi_period, int stoch_period) {
    if (len < rsi_period + stoch_period) return 50.0;
    double rsis[256];
    int n = 0;
    for (int i = rsi_period; i < len && n < 256; i++) {
        rsis[n++] = rsi_step(prices + i - rsi_period, rsi_period + 1, rsi_period);
    }
    if (n < stoch_period) return 50.0;
    double minv = rsis[n-1], maxv = rsis[n-1];
    for (int i = n - stoch_period; i < n; i++) {
        if (rsis[i] < minv) minv = rsis[i];
        if (rsis[i] > maxv) maxv = rsis[i];
    }
    double last = rsis[n-1];
    return (maxv > minv) ? 100.0 * (last - minv) / (maxv - minv) : 50.0;
}
