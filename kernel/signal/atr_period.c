#include <stdint.h>

uint32_t adaptive_atr_period(double vol) {
    if (vol > 0.8) return 7;
    if (vol > 0.4) return 14;
    return 21;
}
