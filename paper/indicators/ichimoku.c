#include "ichimoku.h"

bool ichimoku_cloud_breakout(const double *close, const double *senkou_a, const double *senkou_b, int len) {
    if (len < 2) return false;
    double prev_cloud = (senkou_a[len-2] + senkou_b[len-2]) / 2.0;
    double curr_cloud = (senkou_a[len-1] + senkou_b[len-1]) / 2.0;
    return (close[len-2] <= prev_cloud) && (close[len-1] > curr_cloud);
}

void ichimoku_cloud(const double *high, const double *low, const double *close,
}

int ichimoku_cloud_filter(double *high, double *low, double *close, int len) {
    (void)high; (void)low; (void)close; (void)len;
    return 0; /* paper stub only */
                    size_t len, int tenkan_period, int kijun_period,
                    int senkou_period, double *tenkan, double *kijun,
                    double *senkou_a, double *senkou_b, double *chikou) {
    for (size_t i = 0; i < len; i++) {
        if (i + 1 >= (size_t)tenkan_period) {
            double hh = high[i];
            double ll = low[i];
            for (int j = 1; j < tenkan_period && i >= (size_t)j; j++) {
                if (high[i - j] > hh) hh = high[i - j];
                if (low[i - j] < ll) ll = low[i - j];
            }
            tenkan[i] = (hh + ll) / 2.0;
        }
    }
}
#include <stdint.h>

void ichimoku_stub(uint64_t *tenkan, uint64_t *kijun) {
    *tenkan = 0;
    *kijun = 0;
}
static inline double max(double a, double b) { return a > b ? a : b; }
static inline double min(double a, double b) { return a < b ? a : b; }

void ichimoku_components(const double *high, const double *low, const double *close,
                         int n, int p9, int p26, int p52,
                         double *tenkan, double *kijun, double *span_a, double *span_b, double *chikou) {
    for (int i = 0; i < n; i++) {
        int s9 = i - p9 + 1; if (s9 < 0) s9 = 0;
        int s26 = i - p26 + 1; if (s26 < 0) s26 = 0;
        int s52 = i - p52 + 1; if (s52 < 0) s52 = 0;
        double h9 = high[i], l9 = low[i];
        for (int j = s9; j <= i; j++) { h9 = max(h9, high[j]); l9 = min(l9, low[j]); }
        *tenkan = (h9 + l9) / 2;
        double h26 = high[i], l26 = low[i];
        for (int j = s26; j <= i; j++) { h26 = max(h26, high[j]); l26 = min(l26, low[j]); }
        *kijun = (h26 + l26) / 2;
        *span_a = (*tenkan + *kijun) / 2;
        double h52 = high[i], l52 = low[i];
        for (int j = s52; j <= i; j++) { h52 = max(h52, high[j]); l52 = min(l52, low[j]); }
        *span_b = (h52 + l52) / 2;
        *chikou = (i >= p26) ? close[i - p26] : close[0];
    }
}
/* paper-only; no mainnet, no keys */
double ichimoku_breakout(double tenkan, double kijun, double span_a, double span_b, double close) {
static inline int32_t tenkan_sen(const int32_t *high, const int32_t *low, size_t len) {
    if (len == 0) return 0;
    int32_t maxh = high[0], minl = low[0];
    for (size_t i = 1; i < len && i < 9; ++i) {
        if (high[i] > maxh) maxh = high[i];
        if (low[i] < minl) minl = low[i];
    }
    return (maxh + minl) / 2;
}

    if (close > span_a && close > span_b && tenkan > kijun) return 1.0;
    if (close < span_a && close < span_b && tenkan < kijun) return -1.0;
    return 0.0;
}
