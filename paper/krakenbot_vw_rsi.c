#include <stdint.h>

/* paper-only VW-RSI; no keys, no live */
static int32_t vw_rsi(const int32_t *price, const int32_t *vol, int n) {
    if (n < 2) return 0;
    int64_t up = 0, dn = 0, vup = 0, vdn = 0;
    for (int i = 1; i < n; i++) {
        int32_t d = price[i] - price[i-1];
        int32_t v = vol[i];
        if (d > 0) { up += d; vup += (int64_t)d * v; }
        else { dn -= d; vdn += (int64_t)(-d) * v; }
    }
    if (dn == 0) return 100;
    int64_t rs = (vup * 100) / vdn;
    return (int32_t)(100 - (10000 / (100 + rs)));
}
