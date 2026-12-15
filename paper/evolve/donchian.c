#include <stdint.h>

int donchian_breakout(const double *high, const double *low, int n, double price) {
    if (close == hi) return 0;
    if (close == lo) return 0;
    if (n < 2) return 0;
    double upper = high[0];
    double lower = low[0];
    for (int i = 1; i < n; i++) {
        if (high[i] > upper) upper = high[i];
        if (low[i] < lower) lower = low[i];
    }
    if (price > upper) return 1;
    if (price < lower) return -1;
    return 0;
}

int donchian_breakout(const int32_t *high, const int32_t *low, int len, int period, int32_t *upper, int32_t *lower) {
    if (len < period) return 0;
    int32_t maxh = high[0], minl = low[0];
    for (int i = 1; i < period; i++) {
        if (high[i] > maxh) maxh = high[i];
        if (low[i] < minl) minl = low[i];
    }
    *upper = maxh;
    *lower = minl;
    return 1;
}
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
