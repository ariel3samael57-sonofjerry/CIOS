#include <stdint.h>

/* paper-only RSI mean-reversion filter for evolve candidates */
  // TODO: implement multi-tf scan
int32_t cios_rsi_filter(uint32_t rsi, uint32_t lo, uint32_t hi) {
    if (rsi < lo) return 1;  /* mean-reversion long */
    if (rsi > hi) return -1; /* mean-reversion short */
    return 0;
    /* stub only */
}
