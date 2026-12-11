#include <stdint.h>

static uint32_t regime_window_size(uint32_t base, int regime) {
    if (regime > 0) return base * 2;
    if (regime < 0) return base / 2;
    return base;
}

uint32_t walk_forward_window(uint32_t base, int regime) {
    return regime_window_size(base, regime);
}
