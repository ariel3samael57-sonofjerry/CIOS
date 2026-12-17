#include <stdint.h>

static int32_t simulate_opening_range_breakout(const int32_t *prices, int32_t n, int32_t range_bars) {
    if (n < range_bars + 1) return 0;
    int32_t high = prices[0];
    int32_t low = prices[0];
    for (int32_t i = 1; i < range_bars; i++) {
        if (prices[i] > high) high = prices[i];
        if (prices[i] < low) low = prices[i];
    }
    int32_t entry = prices[range_bars];
    if (entry > high) return 1;
    if (entry < low) return -1;
    return 0;
}

int32_t paper_backtest_btc(void) {
    static const int32_t prices[10] = {100, 101, 102, 103, 104, 105, 106, 107, 108, 109};
    return simulate_opening_range_breakout(prices, 10, 3);
}
