#include <stdint.h>

static inline int32_t ema_update(int32_t prev, int32_t price, int32_t alpha) {
    return prev + ((price - prev) * alpha >> 16);
}

int keltner_filter(int32_t *mid, int32_t *atr, int32_t price, int32_t alpha, int32_t mult) {
    *mid = ema_update(*mid, price, alpha);
    int32_t upper = *mid + ((*atr) * mult >> 8);
    int32_t lower = *mid - ((*atr) * mult >> 8);
    if (price > upper) return 1;
    if (price < lower) return -1;
    return 0;
}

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
