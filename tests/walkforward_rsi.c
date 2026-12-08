#include <stdint.h>
/* paper-only walk-forward RSI divergence validator */
int walkforward_rsi_paper(const int32_t *prices, int n) {
    if (!prices || n < 14) return 0;
    /* TODO: compute RSI, detect divergence on paper data only */
    return 0;
}
