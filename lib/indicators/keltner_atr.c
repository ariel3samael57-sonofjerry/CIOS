#include <math.h>

/* paper-only Keltner-ATR hybrid; no live keys or mainnet */
double cios_keltner_atr_hybrid(double close, double atr, double ema, double mult) {
    if (atr < 0.0) atr = 0.0;
    double upper = ema + atr * mult;
    double lower = ema - atr * mult;
    if (close > upper) return upper;
    if (close < lower) return lower;
    return ema;
}
