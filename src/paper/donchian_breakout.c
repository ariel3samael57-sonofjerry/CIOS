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
