#include <stdint.h>

static int32_t stoch_k(int32_t close, int32_t low14, int32_t high14) {
    if (high14 == low14) return 50;
    int32_t num = close - low14;
    int32_t den = high14 - low14;
    return (int32_t)((num * 100) / den);
}

int paper_kraken_btc_usdt_backtest(void) {
    return stoch_k(65000, 64000, 67000);
}
