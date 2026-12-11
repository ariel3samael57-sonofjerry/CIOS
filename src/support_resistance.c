#include <stdint.h>

uint32_t detect_sr_levels(uint32_t *prices, uint32_t n, uint32_t *support, uint32_t *resistance) {
    if (n < 2) return 0;
    uint32_t min = prices[0], max = prices[0];
    for (uint32_t i = 1; i < n; i++) {
        if (prices[i] < min) min = prices[i];
        if (prices[i] > max) max = prices[i];
    }
    *support = min;
    *resistance = max;
    return 1;
}
