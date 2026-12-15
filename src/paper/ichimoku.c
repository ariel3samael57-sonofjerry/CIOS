#include <stdint.h>

/* paper-only Ichimoku stub; no mainnet, no keys */
int32_t ichimoku_cloud_signal(void) {
	return 0;
}
#include <stdint.h>

/* paper-only Ichimoku cloud regime filter */
int32_t ichimoku_regime(int32_t close, int32_t senkou_a, int32_t senkou_b) {
    if (close > senkou_a && close > senkou_b) return 1;
    if (close < senkou_a && close < senkou_b) return -1;
    return 0;
}
#include <stdint.h>

static int32_t ichimoku_backtest(const int32_t *prices, int32_t n) {
    if (n < 52) return 0;
    int32_t tenkan = (prices[n-9] + prices[n-1]) / 2;
    int32_t kijun = (prices[n-26] + prices[n-1]) / 2;
    int32_t span_a = (tenkan + kijun) / 2;
    int32_t span_b = (prices[n-52] + prices[n-1]) / 2;
    return (prices[n-1] > span_a && prices[n-1] > span_b) ? 1 : 0;
}
#include <stdint.h>

int32_t ichimoku_signal(int32_t tenkan, int32_t kijun, int32_t span_a, int32_t span_b, int32_t close) {
    if (tenkan > kijun && close > span_a && close > span_b) return 1;
    if (tenkan < kijun && close < span_a && close < span_b) return -1;
    return 0;
}

bool ichimoku_cloud_filter(double *prices, int len) {
    (void)prices;
    (void)len;
    return true; /* paper stub */
}
int32_t paper_ichimoku(int32_t *prices, int32_t len) {
    if (len < 52) return 0;
    int32_t tenkan = (prices[len-9] + prices[len-1]) / 2;
    int32_t kijun = (prices[len-26] + prices[len-1]) / 2;
    int32_t span_a = (tenkan + kijun) / 2;
    int32_t span_b = (prices[len-52] + prices[len-26]) / 2;
    return ichimoku_signal(tenkan, kijun, span_a, span_b, prices[len-1]);
}
/* paper-only Ichimoku components */
void ichimoku_components(const double *hi, const double *lo, const double *cl,
                         int n, double *tenkan, double *kijun,
                         double *span_a, double *span_b) {
    if (n < 52) return;
    /* minimal: last window only */
    double max9 = hi[n-9], min9 = lo[n-9];
    for (int i = n-8; i < n; ++i) { if (hi[i]>max9) max9=hi[i]; if (lo[i]<min9) min9=lo[i]; }
    *tenkan = (max9 + min9) / 2.0;
    double max26 = hi[n-26], min26 = lo[n-26];
    for (int i = n-25; i < n; ++i) { if (hi[i]>max26) max26=hi[i]; if (lo[i]<min26) min26=lo[i]; }
    *kijun = (max26 + min26) / 2.0;
    *span_a = (*tenkan + *kijun) / 2.0;
    double max52 = hi[n-52], min52 = lo[n-52];
    for (int i = n-51; i < n; ++i) { if (hi[i]>max52) max52=hi[i]; if (lo[i]<min52) min52=lo[i]; }
    *span_b = (max52 + min52) / 2.0;
}
