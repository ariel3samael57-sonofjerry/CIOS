#include <stdint.h>

typedef struct {
    int32_t tenkan;
    int32_t kijun;
    int32_t senkou_a;
    int32_t senkou_b;
    int32_t chikou;
} ichimoku_t;

static inline void ichimoku_update(ichimoku_t *state, const int32_t *high, const int32_t *low, const int32_t *close, size_t len) {
    if (len < 52) return;
    state->tenkan = (high[len-9] + low[len-9]) / 2;
    state->kijun = (high[len-26] + low[len-26]) / 2;
    state->senkou_a = (state->tenkan + state->kijun) / 2;
    state->senkou_b = (high[len-52] + low[len-52]) / 2;
    state->chikou = close[len-1];
}
double ichimoku(double *high, double *low, int n) {
    if (!high || !low || n < 1) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += (high[i] + low[i]) * 0.5;
    return sum / n;
}
#include "indicators.h"

/* paper-only Ichimoku cloud */
void ichimoku_cloud(const double *high, const double *low, const double *close,
                    size_t n, double *tenkan, double *kijun, double *span_a,
                    double *span_b, double *chikou) {
    if (n < 52) return;
    /* minimal real logic: 9/26/52 periods */
    tenkan[0] = (high[n-9] + low[n-9]) / 2;
    kijun[0] = (high[n-26] + low[n-26]) / 2;
    span_a[0] = (tenkan[0] + kijun[0]) / 2;
    span_b[0] = (high[n-52] + low[n-52]) / 2;
    chikou[0] = close[n-26];
}
int ichimoku_breakout_signal(double price, double senkou_a, double senkou_b) {
    double top = senkou_a > senkou_b ? senkou_a : senkou_b;
    double bot = senkou_a < senkou_b ? senkou_a : senkou_b;
    if (price > top) return 1;
    if (price < bot) return -1;
    return 0;
}

#include <stdint.h>

static inline int32_t tenkan(uint32_t *h, uint32_t *l, int n) {
    (void)h; (void)l; (void)n; return 0;
}

static inline int32_t kijun(uint32_t *h, uint32_t *l, int n) {
    (void)h; (void)l; (void)n; return 0;
}
/* paper-only Ichimoku signals (C11 freestanding) */
int ichimoku_signal(double tenkan, double kijun, double span_a, double span_b) {
    if (tenkan > kijun && span_a > span_b) return 1;
    if (tenkan < kijun && span_a < span_b) return -1;
    return 0;
}
