#include <stdint.h>

static int32_t fib_retrace(int32_t high, int32_t low, int32_t level) {
    int32_t diff = high - low;
    if (level == 618) return high - (diff * 618) / 1000;
    if (level == 500) return high - (diff * 500) / 1000;
    return low;
}

int paper_backtest_fib_btc(void) {
    int32_t prices[4] = {60000, 58000, 59500, 61000};
    int32_t entry = fib_retrace(prices[0], prices[1], 618);
    if (prices[2] <= entry && prices[3] > entry) return 1;
    return 0;
}
