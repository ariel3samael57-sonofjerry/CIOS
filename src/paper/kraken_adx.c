#include <stdint.h>

static int adx_trend_strength(const int32_t *high, const int32_t *low, const int32_t *close, size_t n) {
    if (n < 14) return 0;
    int32_t plus_dm = 0, minus_dm = 0, tr = 0;
    for (size_t i = 1; i < n; ++i) {
        int32_t up = high[i] - high[i-1];
        int32_t dn = low[i-1] - low[i];
        if (up > dn && up > 0) plus_dm += up;
        if (dn > up && dn > 0) minus_dm += dn;
        int32_t hl = high[i] - low[i];
        int32_t hc = (high[i] - close[i-1] > 0) ? high[i] - close[i-1] : 0;
        int32_t lc = (low[i-1] - close[i] > 0) ? low[i-1] - close[i] : 0;
        tr += (hl > hc && hl > lc) ? hl : (hc > lc ? hc : lc);
    }
    int32_t dx = (plus_dm > minus_dm) ? (plus_dm - minus_dm) * 100 / (plus_dm + minus_dm + 1) : 0;
    return (dx > 25) ? dx : 0;
}
#include <stdbool.h>

bool paper_kraken_adx_gate(float adx, float threshold) {
    if (adx <= threshold) return false;
    return true;
}
