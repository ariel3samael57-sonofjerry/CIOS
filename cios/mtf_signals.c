#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double price;
    double ema;
} MtfBar;

typedef struct {
    MtfBar fast;
    MtfBar slow;
} MtfState;

static double ema_update(double prev_ema, double price, double alpha) {
    return alpha * price + (1.0 - alpha) * prev_ema;
}

void mtf_init(MtfState *s) {
    s->fast.price = 0.0;
    s->fast.ema = 0.0;
    s->slow.price = 0.0;
    s->slow.ema = 0.0;
}

void mtf_update(MtfState *s, double fast_price, double slow_price) {
    const double fast_alpha = 2.0 / 12.0;
    const double slow_alpha = 2.0 / 26.0;

    if (s->fast.ema == 0.0) {
        s->fast.ema = fast_price;
    } else {
        s->fast.ema = ema_update(s->fast.ema, fast_price, fast_alpha);
    }

    if (s->slow.ema == 0.0) {
        s->slow.ema = slow_price;
    } else {
        s->slow.ema = ema_update(s->slow.ema, slow_price, slow_alpha);
    }

    s->fast.price = fast_price;
    s->slow.price = slow_price;
}

bool mtf_confirm_bullish(const MtfState *s) {
    return s->fast.price > s->fast.ema && s->slow.price > s->slow.ema;
}
