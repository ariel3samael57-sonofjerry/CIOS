#include <stdint.h>

double supertrend(double close, double high, double low, double atr, double mult) {
    double upper = (high + low) / 2 + mult * atr;
    double lower = (high + low) / 2 - mult * atr;
    static double trend = 0;
    trend = (close > upper) ? 1 : (close < lower) ? -1 : trend;
    return trend > 0 ? lower : upper;
}
