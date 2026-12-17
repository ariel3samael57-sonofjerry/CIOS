#include <stdint.h>

int kraken_backtest_session(uint64_t *prices, size_t n) {
    if (!prices || n < 2) return 0;
    int filtered = 0;
    for (size_t i = 1; i < n; i++) {
        if (prices[i] > prices[i-1]) filtered++;
    }
    return filtered;
}
