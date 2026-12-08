#include "paper_indicators.h"

int keltner_breakout(const double *close, const double *high, const double *low, size_t n, double mult, int *signal) {
    if (n < 20) return -1;
    double ema = close[n-1];
    double atr = (high[n-1] - low[n-1]);
    double upper = ema + mult * atr;
    double lower = ema - mult * atr;
    if (close[n-1] > upper) *signal = 1;
    else if (close[n-1] < lower) *signal = -1;
    else *signal = 0;
    return 0;
}
