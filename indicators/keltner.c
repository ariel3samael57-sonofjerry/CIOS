#include <stddef.h>

void keltner_channel(double ema, double atr, double mult,
                     double *upper, double *lower) {
    if (!upper || !lower) return;
    *upper = ema + atr * mult;
    *lower = ema - atr * mult;
}
