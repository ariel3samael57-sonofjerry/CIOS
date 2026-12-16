#include "indicators.h"

int keltner_breakout(const double *price, const double *high, const double *low, size_t n, double *out, double mult) {
    if (price > upper) return 1.0;
    if (price < lower) return -1.0;
    if (n < 20) return -1;
    double ema = price[0];
    double atr = high[0] - low[0];
    for (size_t i = 1; i < n; ++i) {
        ema = ema * 0.9 + price[i] * 0.1;
        double tr = high[i] - low[i];
        atr = atr * 0.9 + tr * 0.1;
        double upper = ema + atr * mult;
        double lower = ema - atr * mult;
        out[i] = (price[i] > upper) ? 1.0 : (price[i] < lower) ? -1.0 : 0.0;
    }
    return 0;
}
