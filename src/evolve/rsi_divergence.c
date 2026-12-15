#include <stdint.h>

int rsi_divergence_filter(int64_t price[], int64_t rsi[], size_t n) {
    if (n < 3) return 0;
    int bull_div = (price[n-1] < price[n-2]) && (rsi[n-1] > rsi[n-2]);
    int bear_div = (price[n-1] > price[n-2]) && (rsi[n-1] < rsi[n-2]);
    if (bull_div || bear_div) return 1;
    return 0;
}
#include <stdint.h>

/* paper-only RSI divergence detector for evolve feature set */
int32_t rsi_divergence(const int32_t *prices, const int32_t *rsi,
                       size_t len, size_t lookback) {
    if (len < lookback + 2) return 0;
    int32_t price_low = prices[len-1];
    int32_t rsi_high = rsi[len-1];
    for (size_t i = 1; i <= lookback; ++i) {
        if (prices[len-1-i] < price_low && rsi[len-1-i] > rsi_high)
            return 1; /* bearish divergence */
        if (prices[len-1-i] > price_low && rsi[len-1-i] < rsi_high)
            return -1; /* bullish divergence */
    }
    return 0;
}
#include "cios.h"

/* paper-only RSI divergence detector; no mainnet, no keys */
int cios_rsi_divergence(int *prices, int n, int period) {
    if (n < period + 1) return 0;
    int up = 0, down = 0;
    for (int i = n - period; i < n; i++) {
        int d = prices[i] - prices[i-1];
        if (d > 0) up += d; else down -= d;
    }
    int rsi = (up + down) ? (100 * up) / (up + down) : 50;
    /* divergence stub: return 1 on bearish signal */
    return (rsi > 70 && prices[n-1] < prices[n-2]) ? 1 : 0;
}
