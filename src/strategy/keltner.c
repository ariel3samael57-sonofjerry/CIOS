#include <stdint.h>

int keltner_filter(double price, double ema, double atr, double mult) {
    double upper = ema + atr * mult;
    double lower = ema - atr * mult;
    if (price > upper || price < lower) return 0;
    return 1;
}
