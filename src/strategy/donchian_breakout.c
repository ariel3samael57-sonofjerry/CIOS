#include <stdint.h>

typedef struct {
    int64_t high;
    int64_t low;
} donchian_t;

static donchian_t donchian_channel(const int64_t *highs, const int64_t *lows, size_t len, size_t period) {
    donchian_t ch = {0, INT64_MAX};
    if (len < period) return ch;
    for (size_t i = len - period; i < len; ++i) {
        if (highs[i] > ch.high) ch.high = highs[i];
        if (lows[i] < ch.low) ch.low = lows[i];
    }
    return ch;
}

int donchian_breakout(const int64_t *closes, const int64_t *highs, const int64_t *lows, size_t len, size_t period) {
    donchian_t ch = donchian_channel(highs, lows, len, period);
    return (closes[len-1] > ch.high) ? 1 : (closes[len-1] < ch.low) ? -1 : 0;
}
