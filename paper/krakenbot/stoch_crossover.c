#include <stdint.h>
static int32_t stoch_k(int32_t close, int32_t low14, int32_t high14) {
    if (high14 == low14) return 50;
    return 100 * (close - low14) / (high14 - low14);
}
int stoch_crossover_backtest(int32_t *closes, int32_t *highs, int32_t *lows, int n) {
    if (n < 14) return 0;
    int32_t k_prev = stoch_k(closes[n-2], lows[n-2], highs[n-2]);
    int32_t k = stoch_k(closes[n-1], lows[n-1], highs[n-1]);
    return (k_prev < 20 && k > 20) || (k_prev > 80 && k < 80);
}
