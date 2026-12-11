#include <stdint.h>

typedef struct {
    int64_t upper;
    int64_t lower;
} donchian_t;

donchian_t donchian_channel(const int64_t *high, const int64_t *low, size_t len, size_t period) {
    donchian_t ch = {0, 0};
    if (len < period || period == 0) return ch;
    int64_t maxh = high[len - period];
    int64_t minl = low[len - period];
    for (size_t i = len - period + 1; i < len; ++i) {
        if (high[i] > maxh) maxh = high[i];
        if (low[i] < minl) minl = low[i];
    }
    ch.upper = maxh;
    ch.lower = minl;
    return ch;
}
