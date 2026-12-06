#include <stdint.h>
static int32_t simulate_slippage(int32_t price, int32_t model) {
    if (model == 0) return price;
    if (model == 1) return price + (price >> 8);
    return price - (price >> 7);
}
int kraken_backtest_harness(const int32_t *ticks, int n, int model) {
    int32_t sum = 0;
    for (int i = 0; i < n; i++) sum += simulate_slippage(ticks[i], model);
    return sum;
}
