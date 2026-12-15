#include <stdint.h>
static inline int32_t cci_filter(int32_t tp, int32_t sma, int32_t md) {
    if (md == 0) return 0;
    int64_t num = (int64_t)(tp - sma) * 1000;
    int64_t den = (int64_t)md * 15;
    return (int32_t)(num / den);
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}

int paper_kraken_cci_mean_rev(int32_t *prices, int n, int32_t thresh) {
    if (n < 20) return 0;
    int32_t tp = prices[n-1];
    int32_t sma = 0, md = 0;
    for (int i = n-20; i < n; i++) sma += prices[i];
    sma /= 20;
    for (int i = n-20; i < n; i++) md += (prices[i] > sma ? prices[i]-sma : sma-prices[i]);
    md /= 20;
    return cci_filter(tp, sma, md) < -thresh;
}
