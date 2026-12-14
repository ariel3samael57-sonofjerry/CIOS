#include <stdint.h>

/* paper-only krakenbot regime switch backtest */
int kraken_regime_backtest(uint32_t *prices, size_t n, int *switches) {
    if (!prices || !switches || n < 2) return -1;
    int count = 0;
    for (size_t i = 1; i < n; i++) {
        if ((prices[i] > prices[i-1]) != (prices[i-1] > prices[i-2])) {
            switches[count++] = (int)i;
        }
    }
    return count;
}
