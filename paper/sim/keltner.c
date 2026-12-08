#include <stdint.h>

typedef struct {
    double ema;
    double atr;
} KeltnerState;

static inline double ema_update(double prev, double price, double alpha) {
    return prev * (1.0 - alpha) + price * alpha;
}

int keltner_breakout(KeltnerState *st, double price, double high, double low, double close, uint32_t period) {
    if (period == 0) period = 20;
    double alpha = 2.0 / (period + 1);
    double tr = high - low;
    if (st->ema == 0.0) {
        st->ema = close;
        st->atr = tr;
        return 0;
    }
    st->ema = ema_update(st->ema, close, alpha);
    st->atr = ema_update(st->atr, tr, alpha);
    double upper = st->ema + st->atr * 2.0;
    double lower = st->ema - st->atr * 2.0;
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}
