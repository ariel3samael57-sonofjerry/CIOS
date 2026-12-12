#include <stdint.h>

static int32_t fib_retrace(int32_t high, int32_t low, int32_t level) {
    int32_t range = high - low;
    if (level == 618) return high - ((range * 618) / 1000);
    if (level == 382) return high - ((range * 382) / 1000);
    return low;
}

int paper_kraken_walkforward(const int32_t *prices, int32_t n) {
    if (n < 3) return 0;
    int32_t entry = fib_retrace(prices[0], prices[1], 618);
    for (int32_t i = 2; i < n; i++) if (prices[i] <= entry) return 1;
    return 0;
}
