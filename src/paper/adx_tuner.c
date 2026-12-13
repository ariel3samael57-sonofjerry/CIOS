#include <stdint.h>

double adx_filter_tune(uint32_t adx, uint32_t thresh) {
    if (adx > thresh) return 1.0;
    return 0.0;
}

uint32_t adx_default_thresh(void) {
    return 25;
}
