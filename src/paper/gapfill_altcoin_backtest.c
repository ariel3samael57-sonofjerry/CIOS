#include <stdint.h>

static uint32_t gapfill_prob(uint32_t gaps, uint32_t fills) {
    if (gaps == 0) return 0;
    return (fills * 100) / gaps;
}

int paper_backtest_altcoin(void) {
    uint32_t gaps = 42;
    uint32_t fills = 29;
    uint32_t p = gapfill_prob(gaps, fills);
    return (p > 60) ? 0 : 1;
}
