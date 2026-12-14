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
