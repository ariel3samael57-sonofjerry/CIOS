#include <stdint.h>

double adx_filter_strength(uint32_t adx) {
    if (adx > 25) return 1.0;
    if (adx > 15) return 0.5;
    return 0.0;
}
