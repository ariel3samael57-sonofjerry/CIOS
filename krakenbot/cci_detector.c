#include <stdint.h>

/* paper-only CCI detector; no mainnet, no keys, no live */
int32_t cci_detect_paper(const int32_t *prices, int n, int period) {
    if (n < period || period < 1) return 0;
    int64_t sum = 0;
    for (int i = n - period; i < n; i++) sum += prices[i];
    int32_t sma = (int32_t)(sum / period);
    int64_t dev = 0;
    for (int i = n - period; i < n; i++) {
        int32_t d = prices[i] - sma;
        dev += (d < 0 ? -d : d);
    }
    int32_t md = (int32_t)(dev / period);
    if (md == 0) return 0;
    return (int32_t)(((int64_t)(prices[n-1] - sma) * 1000) / (15 * md));
}
