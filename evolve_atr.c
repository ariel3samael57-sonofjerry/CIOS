#include <stdint.h>

uint32_t evolve_atr_period(uint32_t base, uint32_t vol) {
    if (vol > 100) return base / 2;
    if (vol < 20) return base * 2;
    return base;
}
