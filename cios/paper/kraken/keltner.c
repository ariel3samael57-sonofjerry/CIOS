#include <stdint.h>

/* Paper-only Keltner channel volatility filter (C11, no libc) */
void keltner_filter(const double *close, const double *high, const double *low,
                    double *upper, double *mid, double *lower,
                    size_t n, double ema, double atr, double mult) {
    if (n == 0) return;
    double ema_val = ema;
    double atr_val = atr;
    for (size_t i = 0; i < n; ++i) {
        ema_val = ema_val * 0.9 + close[i] * 0.1;
        double tr = high[i] - low[i];
        atr_val = atr_val * 0.9 + tr * 0.1;
        mid[i] = ema_val;
        upper[i] = ema_val + atr_val * mult;
        lower[i] = ema_val - atr_val * mult;
    }
}
