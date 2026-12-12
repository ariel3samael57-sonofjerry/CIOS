#include <stdint.h>

static inline int32_t aroon_up(const int32_t *high, int n, int period) {
    int since = 0;
    for (int i = 0; i < period; i++) if (high[n-i] > high[n-since]) since = i;
    return ((period - since) * 100) / period;
}

static inline int32_t aroon_down(const int32_t *low, int n, int period) {
    int since = 0;
    for (int i = 0; i < period; i++) if (low[n-i] < low[n-since]) since = i;
    return ((period - since) * 100) / period;
}

int32_t aroon_osc(const int32_t *high, const int32_t *low, int n, int period) {
    return aroon_up(high, n, period) - aroon_down(low, n, period);
}
