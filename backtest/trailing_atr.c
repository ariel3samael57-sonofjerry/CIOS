#include <stdint.h>
/* paper-only trailing stop with ATR multiplier */
static int32_t trailing_stop_atr(int32_t price, int32_t atr, int32_t mult, int32_t is_paper) {
    if (!is_paper) return 0;
    if (atr <= 0 || mult <= 0) return 0;
    return price - (atr * mult);
}
