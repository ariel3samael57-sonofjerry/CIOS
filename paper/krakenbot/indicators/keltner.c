#include <stdint.h>

void keltner_channel(const double *close, const double *high, const double *low,
                     size_t len, int period, double mult,
                     double *upper, double *middle, double *lower) {
    if (len < (size_t)period) return;
    double ema = close[0];
    double atr = high[0] - low[0];
    for (size_t i = 1; i < len; i++) {
        ema = ema * 0.9 + close[i] * 0.1;
        double tr = high[i] - low[i];
        atr = atr * 0.9 + tr * 0.1;
        middle[i] = ema;
        upper[i] = ema + mult * atr;
        lower[i] = ema - mult * atr;
    }
}
