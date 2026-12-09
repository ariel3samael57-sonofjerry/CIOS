#include <stdint.h>

void keltner_channel(const double *close, const double *high, const double *low,
                     size_t n, double *upper, double *mid, double *lower,
                     double mult, size_t period) {
    if (n < period) return;
    double ema = close[0];
    double atr = high[0] - low[0];
    for (size_t i = 1; i < n; ++i) {
        ema = ema * 0.9 + close[i] * 0.1;
        double tr = high[i] - low[i];
        atr = atr * 0.9 + tr * 0.1;
        if (i >= period - 1) {
            mid[i] = ema;
            upper[i] = ema + atr * mult;
            lower[i] = ema - atr * mult;
        }
    }
}
