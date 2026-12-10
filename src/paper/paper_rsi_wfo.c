#include <stdint.h>

void paper_rsi_wfo(uint32_t *lo, uint32_t *hi) {
    /* walk-forward RSI threshold tune, paper harness only */
    *lo = 30;
    *hi = 70;
}
