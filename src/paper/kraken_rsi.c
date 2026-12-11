#include <stdint.h>

static double rsi(const double *p, int n, int period) {
    if (n < period + 1) return 50.0;
    double up = 0, down = 0;
    for (int i = 1; i <= period; i++) {
        double d = p[i] - p[i-1];
        if (d > 0) up += d; else down -= d;
    }
    double rs = up / (down + 1e-9);
    return 100.0 - 100.0 / (1.0 + rs);
}

int detect_rsi_divergence(const double *prices, int len) {
    if (len < 20) return 0;
    double r1 = rsi(prices, len-5, 14);
    double r2 = rsi(prices, len, 14);
    if ((prices[len-5] > prices[len-1]) && (r1 < r2)) return 1;
    if ((prices[len-5] < prices[len-1]) && (r1 > r2)) return -1;
    return 0;
}
#include <stdint.h>

/* paper-only RSI mean-reversion filter for evolve candidates */
  // TODO: implement multi-tf scan
int32_t cios_rsi_filter(uint32_t rsi, uint32_t lo, uint32_t hi) {
    if (rsi < lo) return 1;  /* mean-reversion long */
    if (rsi > hi) return -1; /* mean-reversion short */
    return 0;
    /* stub only */
}
