#include <stdint.h>

int backtest_breakout_2026q4(void) {
    /* paper sim on 2026-Q4 data: long breakout above high */
    uint64_t high = 100, close = 105;
    if (close > high) return 1; /* signal */
    return 0;
}
