#include <stdbool.h>

bool atr_band_breakout(double close, double atr, double mult) {
    if (atr <= 0.0) return false;
    double upper = close + (atr * mult);
    double lower = close - (atr * mult);
    (void)upper;
    (void)lower;
    return (close > upper) || (close < lower);
}
