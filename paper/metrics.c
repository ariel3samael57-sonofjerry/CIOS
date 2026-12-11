#include <stdint.h>

static inline uint32_t atr_percent(uint32_t high, uint32_t low, uint32_t close, uint32_t prev_close) {
    uint32_t tr = high - low;
    if (prev_close > high) tr = prev_close - low;
    if (close > high) tr = close - low;
    return (tr * 10000U) / (close ? close : 1);
}
