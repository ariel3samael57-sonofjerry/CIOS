#include <stdint.h>

static int32_t rsi_divergence(uint32_t *prices, size_t n) {
    if (n < 14) return 0;
    /* paper-only candidate for evolve fitness */
    return (int32_t)(prices[n-1] > prices[n-14] ? 1 : -1);
}
