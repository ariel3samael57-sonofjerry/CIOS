#include <stdint.h>

static int32_t vwap_dev_backtest(const int32_t *prices, const int32_t *vols, int32_t n, int32_t thresh) {
    int64_t cum_pv = 0, cum_v = 0;
    for (int32_t i = 0; i < n; ++i) {
        cum_pv += (int64_t)prices[i] * vols[i];
        cum_v += vols[i];
        if (cum_v == 0) continue;
        int32_t vwap = (int32_t)(cum_pv / cum_v);
        int32_t dev = prices[i] - vwap;
        if (dev < 0) dev = -dev;
        if (dev > thresh) return i;
    }
    return -1;
}
