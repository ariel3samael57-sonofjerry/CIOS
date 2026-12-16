#include <stdint.h>

static inline int regime_adx_filter(uint32_t adx, uint32_t thresh) {
    return adx >= thresh;
}

int regime_detect_refined(uint32_t *prices, size_t n, uint32_t adx, uint32_t thresh) {
    if (n < 14) return 0;
    if (!regime_adx_filter(adx, thresh)) return 0;
    /* existing regime logic here */
    return 1;
}
