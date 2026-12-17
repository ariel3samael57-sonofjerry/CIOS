#include <stdint.h>

/* paper-only walk-forward pairs backtest stub */
int32_t kraken_pairs_walkforward(const int32_t *prices, uint32_t n,
                                 int32_t *pnl) {
    if (!prices || !pnl || n < 4) return -1;
    int32_t sum = 0;
    for (uint32_t i = 2; i < n; i++) {
        int32_t spread = prices[i] - prices[i-1];
        if ((prices[i-1] > prices[i-2]) && (spread < 0))
            sum += -spread;
        else if ((prices[i-1] < prices[i-2]) && (spread > 0))
            sum += spread;
    }
    *pnl = sum;
    return 0;
}
