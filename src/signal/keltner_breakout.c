#include <stdint.h>

/* paper-only Keltner breakout: returns +1 long, -1 short, 0 none */
int32_t keltner_breakout(int32_t close, int32_t ema, int32_t atr, int32_t mult)
{
    if (atr <= 0 || mult <= 0)
        return 0;
    int32_t upper = ema + atr * mult;
    int32_t lower = ema - atr * mult;
    if (close > upper)
        return 1;
    if (close < lower)
        return -1;
    return 0;
}
