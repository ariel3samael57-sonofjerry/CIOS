#include "indicators.h"

void keltner_channel(const double *close, const double *high, const double *low,
                     size_t len, double *upper, double *middle, double *lower,
                     int period, double mult) {
    if (len < (size_t)period) return;
    ema(close, len, middle, period);
    double atr_val = atr(high, low, close, len, period);
    for (size_t i = 0; i < len; i++) {
        upper[i] = middle[i] + mult * atr_val;
        lower[i] = middle[i] - mult * atr_val;
    }
}
