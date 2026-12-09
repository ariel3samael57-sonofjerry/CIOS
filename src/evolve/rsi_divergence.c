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
