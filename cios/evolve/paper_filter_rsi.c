#include <stdint.h>
static int rsi_divergence(uint32_t *prices, int n) {
    if (n < 14) return 0;
    int up = 0, down = 0;
    for (int i = 1; i < 14; i++) {
        int d = prices[i] - prices[i-1];
        if (d > 0) up += d; else down -= d;
    }
    int rsi = 100 - (100 / (1 + up / (down ? down : 1)));
    return (rsi > 70 || rsi < 30) ? 1 : 0;
}
