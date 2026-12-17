#include <stdint.h>

static int32_t donchian_breakout(const int32_t *high, const int32_t *low, const int32_t *close, int len, int period) {
    if (len < period) return 0;
    int32_t upper = high[0];
    int32_t lower = low[0];
    for (int i = 1; i < period; i++) {
        if (high[i] > upper) upper = high[i];
        if (low[i] < lower) lower = low[i];
    }
    if (close[len-1] > upper) return 1;
    if (close[len-1] < lower) return -1;
    return 0;
}
#include <stdint.h>

static inline int donchian_breakout(const double *high, const double *low,
                                    const double *close, int n, int len) {
    if (len < n + 1) return 0;
    double up = high[len - n - 1];
    double dn = low[len - n - 1];
    for (int i = len - n; i < len; ++i) {
        if (high[i] > up) up = high[i];
        if (low[i] < dn) dn = low[i];
    }
    if (close[len - 1] > up) return 1;
    if (close[len - 1] < dn) return -1;
    return 0;
}
