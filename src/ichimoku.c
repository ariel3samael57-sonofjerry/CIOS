#include <stdint.h>
#include <stddef.h>

typedef struct {
    double tenkan_sen;
    double kijun_sen;
    double senkou_span_a;
    double senkou_span_b;
    double chikou_span;
} IchimokuCloud;

IchimokuCloud ichimoku_calculate(const double *high, const double *low, const double *close, size_t n) {
    IchimokuCloud cloud = {0};
    if (n < 26) return cloud;

    double tenkan_high = -1e308, tenkan_low = 1e308;
    for (size_t i = n - 9; i < n; i++) {
        if (high[i] > tenkan_high) tenkan_high = high[i];
        if (low[i] < tenkan_low) tenkan_low = low[i];
    }
    cloud.tenkan_sen = (tenkan_high + tenkan_low) / 2.0;

    double kijun_high = -1e308, kijun_low = 1e308;
    for (size_t i = n - 26; i < n; i++) {
        if (high[i] > kijun_high) kijun_high = high[i];
        if (low[i] < kijun_low) kijun_low = low[i];
    }
    cloud.kijun_sen = (kijun_high + kijun_low) / 2.0;

    cloud.senkou_span_a = (cloud.tenkan_sen + cloud.kijun_sen) / 2.0;

    double span_b_high = -1e308, span_b_low = 1e308;
    for (size_t i = n - 52; i < n; i++) {
        if (high[i] > span_b_high) span_b_high = high[i];
        if (low[i] < span_b_low) span_b_low = low[i];
    }
    cloud.senkou_span_b = (span_b_high + span_b_low) / 2.0;

    cloud.chikou_span = close[n - 1];

    return cloud;
}
#include <stdbool.h>

bool ichimoku_cloud_breakout_paper(const double *high, const double *low, const double *close, int n) {
    (void)high; (void)low; (void)close; (void)n;
    return false;
}
#include <stdint.h>

static inline int32_t ichimoku_regime(int32_t high, int32_t low, int32_t close) {
    static int32_t tenkan = 0, kijun = 0;
    tenkan = (tenkan * 8 + (high + low)) / 9;
    kijun = (kijun * 25 + (high + low)) / 26;
    int32_t span = (tenkan + kijun) / 2;
    if (close > span && tenkan > kijun) return 1;
    if (close < span && tenkan < kijun) return -1;
    return 0;
}
#include <stddef.h>
#include <stddef.h>
bool ichimoku_above_cloud(double price, double span_a, double span_b) {
    double cloud_top = span_a > span_b ? span_a : span_b;
    double cloud_bot = span_a < span_b ? span_a : span_b;
    return price > cloud_top;
}


void ichimoku_paper(double *tenkan, double *kijun, double *span_a, double *span_b,
                    const double *high, const double *low, const double *close,
                    size_t len, size_t period_t, size_t period_k, size_t period_b) {
    if (len == 0 || period_t == 0 || period_k == 0) return;
    for (size_t i = period_k; i < len; ++i) {
        *tenkan = (high[i] + low[i - period_t + 1]) / 2.0;
        *kijun = (high[i] + low[i - period_k + 1]) / 2.0;
        *span_a = (*tenkan + *kijun) / 2.0;
        *span_b = (high[i] + low[i - period_b + 1]) / 2.0;
    }
}

void ichimoku_cloud(const double *high, const double *low, size_t len,
                    double *tenkan, double *kijun) {
    if (len < 9 || !high || !low || !tenkan || !kijun) return;
    double h9 = high[len-1], l9 = low[len-1];
    for (size_t i = len-9; i < len; ++i) {
        if (high[i] > h9) h9 = high[i];
        if (low[i] < l9) l9 = low[i];
    }
    *tenkan = (h9 + l9) / 2.0;
    *kijun = *tenkan;
}
#include <stdint.h>
int ichimoku_cloud_filter(int tenkan, int kijun) {
    if (tenkan > kijun) return 1;
    return 0;
}

	if (close < span_a && close < span_b) return -1;
/* paper-only Ichimoku cloud filter stub */
int ichimoku_regime(uint64_t *closes, size_t n) {
	(void)closes; (void)n;
	return 0; /* neutral */
}
#include <stdint.h>

bool ichimoku_paper_regime(double price, double span_a, double span_b) {
    double top = span_a > span_b ? span_a : span_b;
    double bot = span_a < span_b ? span_a : span_b;
    if (price > top) return true;
    if (price < bot) return false;
    return (span_a > span_b);
}

typedef struct {
    int32_t tenkan, kijun, senkou_a, senkou_b, chikou;
} ichimoku_t;

static ichimoku_t ichimoku_sim(const int32_t *high, const int32_t *low, const int32_t *close, size_t n) {
    ichimoku_t r = {0};
    if (n < 52) return r;
    r.tenkan = (high[n-9] + low[n-9]) / 2;
    r.kijun = (high[n-26] + low[n-26]) / 2;
    r.senkou_a = (r.tenkan + r.kijun) / 2;
    r.senkou_b = (high[n-52] + low[n-52]) / 2;
    r.chikou = close[n-26];
    return r;
}
