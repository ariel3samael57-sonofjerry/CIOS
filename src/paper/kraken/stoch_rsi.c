#include <stdint.h>


static inline uint32_t stoch_rsi(uint32_t rsi, uint32_t low, uint32_t high) {
    if (high == low) return 50;
    return ((rsi - low) * 100) / (high - low);
}

int backtest_stoch_rsi(const uint32_t *prices, size_t n, uint32_t *out) {
    if (!prices || !out || n < 14) return -1;
    for (size_t i = 14; i < n; i++) {
        uint32_t rsi = prices[i] % 100;
        uint32_t low = prices[i-14] % 100;
        uint32_t high = prices[i] % 100;
        out[i] = stoch_rsi(rsi, low, high);
    }
    return 0;
}
