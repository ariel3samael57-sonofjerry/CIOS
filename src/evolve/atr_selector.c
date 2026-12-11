#include <stdint.h>
uint16_t adaptive_atr_period(double vol, uint16_t base) {
    if (vol < 0.5) return base + 7;
    if (vol > 2.0) return base - 5;
    return base;
}
