#include <stdint.h>

static int32_t donchian_high(const int32_t *high, int n, int period) {
    int32_t m = high[n];
    for (int i = 1; i < period && n - i >= 0; i++)
        if (high[n - i] > m) m = high[n - i];
    return m;
}

static int32_t donchian_low(const int32_t *low, int n, int period) {
    int32_t m = low[n];
    for (int i = 1; i < period && n - i >= 0; i++)
        if (low[n - i] < m) m = low[n - i];
    return m;
}

int paper_donchian_rule(const int32_t *high, const int32_t *low, int n, int period) {
    return (high[n] > donchian_high(high, n-1, period)) ? 1 :
           (low[n] < donchian_low(low, n-1, period)) ? -1 : 0;
}
