#include <stdint.h>

static int stoch_backtest_2026(const int32_t *closes, const int32_t *highs, const int32_t *lows, size_t n, int32_t *k_out) {
    if (n < 14) return 0;
    for (size_t i = 13; i < n; ++i) {
        int32_t hh = highs[i], ll = lows[i];
        for (size_t j = i-13; j < i; ++j) {
            if (highs[j] > hh) hh = highs[j];
            if (lows[j] < ll) ll = lows[j];
        }
        int32_t den = hh - ll;
        k_out[i] = den ? (100 * (closes[i] - ll) / den) : 50;
    }
    return 1;
}
