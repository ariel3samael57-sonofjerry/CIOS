#include <stdint.h>

int keltner_breakout(double price, double ema, double atr, double mult) {
    double upper = ema + atr * mult;
    double lower = ema - atr * mult;
    if (price > upper) return 1;
    if (price < lower) return -1;
    return 0;
}
