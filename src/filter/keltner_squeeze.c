#include <stdbool.h>

bool keltner_squeeze(double ema, double atr, double mult, double threshold) {
    if (atr <= 0.0 || threshold <= 0.0) return false;
    double width = 2.0 * atr * mult;
    double ratio = width / (ema > 0.0 ? ema : 1.0);
    return ratio < threshold;
}
