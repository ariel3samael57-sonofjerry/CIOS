#include "indicators.h"

int keltner_breakout(const double *price, const double *atr, int n, double mult, int *signal) {
    if (!price || !atr || n < 1 || !signal) return -1;
    double ema = price[n-1];
    double upper = ema + mult * atr[n-1];
    double lower = ema - mult * atr[n-1];
    if (price[n-1] > upper) *signal = 1;
    else if (price[n-1] < lower) *signal = -1;
    else *signal = 0;
    return 0;
}
