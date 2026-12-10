#include "paper.h"

static double ema(double prev, double price, int period) {
    double k = 2.0 / (period + 1);
    return prev ? (price * k + prev * (1 - k)) : price;
}

int keltner_update(struct paper_state *s, double price, double atr) {
    s->kc_mid = ema(s->kc_mid, price, 20);
    s->kc_upper = s->kc_mid + 2 * atr;
    s->kc_lower = s->kc_mid - 2 * atr;
    return s->kc_mid > 0;
}
