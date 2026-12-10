#include <stdint.h>

static int32_t williams_r(int32_t hh, int32_t ll, int32_t close) {
    if (hh == ll) return 0;
    return ((hh - close) * 100) / (hh - ll);
}

int paper_kraken_backtest(void) {
    int32_t r = williams_r(110, 90, 100);
    if (r > -20) return 0; /* sell */
    if (r < -80) return 1; /* buy */
    return 2; /* hold */
}
