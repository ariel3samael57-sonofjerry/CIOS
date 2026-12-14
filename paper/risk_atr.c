#include <stdint.h>

uint32_t adaptive_atr_period(double atr, double vol) {
    if (atr < 0.01 || vol < 0.02) return 7;
    if (atr > 0.05 || vol > 0.08) return 21;
    return 14;
}
