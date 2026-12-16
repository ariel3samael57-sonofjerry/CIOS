#include <stdint.h>

void paper_keltner_channel(const double *close, const double *high, const double *low,
                           double *upper, double *middle, double *lower,
                           size_t n, double ema_period, double atr_mult) {
    if (n == 0) return;
    double ema = close[0];
    double atr = high[0] - low[0];
    for (size_t i = 1; i < n; ++i) {
        ema = ema + (close[i] - ema) / ema_period;
        double tr = high[i] - low[i];
        atr = atr + (tr - atr) / ema_period;
        middle[i] = ema;
        upper[i] = ema + atr * atr_mult;
        lower[i] = ema - atr * atr_mult;
    }
}

typedef struct {
    double middle;
    double upper;
    double lower;
} keltner_t;

static double ema(double prev, double price, double alpha) {
    return prev * (1.0 - alpha) + price * alpha;
}

keltner_t keltner_update(double price, double atr, double *ema_state, double alpha, double mult) {
    keltner_t k;
    *ema_state = ema(*ema_state, price, alpha);
    k.middle = *ema_state;
    k.upper = k.middle + atr * mult;
    k.lower = k.middle - atr * mult;
    return k;
}
