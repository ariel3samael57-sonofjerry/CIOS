#include <stddef.h>

bool ichimoku_paper_filter(double close, double span_a, double span_b) {
    if (close > span_a && close > span_b) return true;
    return false;
}

static double avg(const double *p, size_t i, size_t p9, size_t p26) {
    double hi = p[i], lo = p[i];
    for (size_t j = 0; j < p9 && i >= j; ++j) { if (p[i-j] > hi) hi = p[i-j]; if (p[i-j] < lo) lo = p[i-j]; }
    return (hi + lo) / 2.0;
}

int ichimoku_signal(const double *prices, size_t n) {
    if (n < 52) return 0;
    size_t i = n-1;
    double tenkan = avg(prices, i, 9, 0);
    double kijun = avg(prices, i, 26, 0);
    double span_b = avg(prices, i-25, 52, 0);
    if (tenkan > kijun && prices[i] > span_b) return 1;
    if (tenkan < kijun && prices[i] < span_b) return -1;
    return 0;
}
#include <stddef.h>

bool ichimoku_cloud_filter(const double *high, const double *low, const double *close, int len) {
    if (len < 52) return false;
    double tenkan = (high[len-9] + low[len-9]) / 2.0;
    double kijun = (high[len-26] + low[len-26]) / 2.0;
    double span_a = (tenkan + kijun) / 2.0;
    double span_b = (high[len-52] + low[len-52]) / 2.0;
    return close[len-1] > span_a && close[len-1] > span_b;
}

void ichimoku_cloud(const double *high, const double *low, const double *close,
                    double *tenkan, double *kijun, double *span_a,
                    double *span_b, double *chikou, size_t n, size_t p9,
                    size_t p26, size_t p52) {
    for (size_t i = 0; i < n; i++) {
        if (i + 1 >= p9) tenkan[i] = (high[i] + low[i]) / 2; /* stub */
        if (i + 1 >= p26) kijun[i] = (high[i] + low[i]) / 2;
        if (i + 1 >= p52) span_b[i] = (high[i] + low[i]) / 2;
        if (i >= p26) span_a[i] = (tenkan[i - p26] + kijun[i - p26]) / 2;
        if (i + p26 < n) chikou[i] = close[i + p26];
    }
}

int ichimoku_cloud_breakout(const double *high, const double *low, const double *close, size_t n) {
    if (n < 52) return 0;
    double tenkan = (high[n-9] + low[n-9]) / 2.0;
    double kijun = (high[n-26] + low[n-26]) / 2.0;
    double span_b = (high[n-52] + low[n-52]) / 2.0;
    if (close[n-1] > tenkan && close[n-1] > kijun && close[n-1] > span_b) return 1;
    return 0;
}
#include <stddef.h>

int ichimoku_breakout(const double *high, const double *low, const double *close, size_t n, double *signal) {
    if (n < 52 || !high || !low || !close || !signal) return 0;
    double tenkan = (high[n-9] + low[n-9]) / 2.0;
    double kijun = (high[n-26] + low[n-26]) / 2.0;
    *signal = (close[n-1] > tenkan && close[n-1] > kijun) ? 1 : 0;
    return 1;
}
#include <stdint.h>

/* Ichimoku cloud filter for paper strategies (freestanding C11) */
int ichimoku_cloud_filter(const double *high, const double *low, const double *close,
                          size_t len, double *span_a, double *span_b) {
    if (len < 52 || !high || !low || !close || !span_a || !span_b) return 0;
    /* minimal Tenkan/Kijun/Senkou computation */
    double tenkan = (high[len-9] + low[len-9]) / 2.0;
    double kijun = (high[len-26] + low[len-26]) / 2.0;
    *span_a = (tenkan + kijun) / 2.0;
    *span_b = (high[len-52] + low[len-52]) / 2.0;
    return (*span_a > *span_b) ? 1 : -1;
}
#include <stdint.h>

typedef struct {
    int32_t tenkan;
    int32_t kijun;
    int32_t span_a;
    int32_t span_b;
} ichimoku_t;

static inline int32_t avg(int32_t hi, int32_t lo) { return (hi + lo) / 2; }

void ichimoku_update(ichimoku_t *s, const int32_t *hi, const int32_t *lo, size_t n) {
    if (n < 9) return;
    s->tenkan = avg(hi[8], lo[8]);
    if (n >= 26) s->kijun = avg(hi[25], lo[25]);
    if (n >= 52) {
        s->span_a = (s->tenkan + s->kijun) / 2;
        s->span_b = avg(hi[51], lo[51]);
    }
}
#include <stdint.h>
#include <stdint.h>

static inline int32_t ichimoku_tenkan(const int32_t *high, const int32_t *low, int32_t period) {
    /* minimal paper impl */
    return (high[0] + low[0]) / 2;
}

static inline int32_t ichimoku_kijun(const int32_t *high, const int32_t *low, int32_t period) {
    return (high[0] + low[0]) / 2;
}

void ichimoku_cloud(const int32_t *prices, int32_t len, int32_t *out) {
    if (len < 9) return;
    out[0] = ichimoku_tenkan(prices, prices, 9);
    out[1] = ichimoku_kijun(prices, prices, 26);
}

typedef struct {
    int32_t tenkan;
    int32_t kijun;
    int32_t span_a;
    int32_t span_b;
} ichimoku_t;

static ichimoku_t ichimoku_calc(const int32_t *high, const int32_t *low, size_t len) {
    ichimoku_t r = {0};
    if (len < 9) return r;
    r.tenkan = (high[len-9] + low[len-9]) / 2;
    if (len >= 26) r.kijun = (high[len-26] + low[len-26]) / 2;
    if (len >= 52) r.span_b = (high[len-52] + low[len-52]) / 2;
    r.span_a = (r.tenkan + r.kijun) / 2;
    return r;
}
#include <stdint.h>

void ichimoku_components(const double *high, const double *low, const double *close,
                         size_t len, double *tenkan, double *kijun,
                         double *span_a, double *span_b) {
    if (len < 52) return;
    for (size_t i = 0; i < len; ++i) {
        if (i >= 8)  *tenkan = (high[i] + low[i-8]) / 2.0;
        if (i >= 25) *kijun  = (high[i] + low[i-25]) / 2.0;
        if (i >= 25) *span_a = (*tenkan + *kijun) / 2.0;
        if (i >= 51) *span_b = (high[i] + low[i-51]) / 2.0;
    }
}
