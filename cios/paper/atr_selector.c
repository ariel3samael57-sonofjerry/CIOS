#include <stdint.h>
static uint16_t atr_period(uint16_t vol, uint16_t base) {
    if (vol > 800) return base / 2;
    if (vol < 200) return base * 2;
    return base;
}
