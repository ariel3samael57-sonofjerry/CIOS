#include <stdlib.h>
#include "donchian.h"

void donchian_default_config(donchian_config *cfg) {
    if (!cfg) return;
    cfg->period = 20;
    cfg->min_width = 0.0;
    cfg->buffer = 0.0;
}

int donchian_channel(const double *high, const double *low, size_t n, int period,
                     double *upper, double *lower) {
    if (!high || !low || !upper || !lower || period < 1) return -1;
    size_t p = (size_t)period;
    for (size_t i = 0; i < n; i++) {
        upper[i] = lower[i] = 0.0;
        if (i < p) continue;
        double hi = high[i - p], lo = low[i - p];
        for (size_t k = i - p + 1; k < i; k++) {
            if (high[k] > hi) hi = high[k];
            if (low[k] < lo) lo = low[k];
        }
        upper[i] = hi;
        lower[i] = lo;
    }
    return 0;
}

int donchian_breakouts(const double *high, const double *low, const double *close, size_t n,
                       const donchian_config *cfg, donchian_signal *sig) {
    donchian_config c;
    if (cfg) c = *cfg; else donchian_default_config(&c);
    if (!high || !low || !close || !sig || c.period < 1 || c.min_width < 0 || c.buffer < 0)
        return -1;
    double *up = calloc(n ? n : 1, sizeof *up), *lo = calloc(n ? n : 1, sizeof *lo);
    if (!up || !lo) { free(up); free(lo); return -1; }
    donchian_channel(high, low, n, c.period, up, lo);
    int count = 0;
    for (size_t i = 0; i < n; i++) {
        sig[i] = DONCHIAN_NONE;
        if (i < (size_t)c.period) continue;
        double mid = (up[i] + lo[i]) / 2.0;
        if (!(mid > 0.0)) continue;
        if ((up[i] - lo[i]) / mid < c.min_width) continue;
        if (close[i] > up[i] * (1.0 + c.buffer)) sig[i] = DONCHIAN_LONG;
        else if (close[i] < lo[i] * (1.0 - c.buffer)) sig[i] = DONCHIAN_SHORT;
        if (sig[i] != DONCHIAN_NONE) count++;
    }
    free(up);
    free(lo);
    return count;
}
