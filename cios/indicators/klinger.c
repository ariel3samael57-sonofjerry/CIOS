#include <stdint.h>
#include <stddef.h>

typedef struct {
    double ema_fast;
    double ema_slow;
    double value;
    int initialized;
} KlingerState;

static double ema_update(double prev, double price, double alpha) {
    return alpha * price + (1.0 - alpha) * prev;
}

void klinger_init(KlingerState *s) {
    s->ema_fast = 0.0;
    s->ema_slow = 0.0;
    s->value = 0.0;
    s->initialized = 0;
}

void klinger_update(KlingerState *s, double price, double volume, double prev_price) {
    if (!s->initialized) {
        s->ema_fast = price;
        s->ema_slow = price;
        s->initialized = 1;
        s->value = 0.0;
        return;
    }

    double alpha_fast = 2.0 / 34.0;
    double alpha_slow = 2.0 / 55.0;

    double delta = price - prev_price;
    double signed_volume = volume * (delta >= 0.0 ? 1.0 : -1.0);

    s->ema_fast = ema_update(s->ema_fast, signed_volume, alpha_fast);
    s->ema_slow = ema_update(s->ema_slow, signed_volume, alpha_slow);
    s->value = s->ema_fast - s->ema_slow;
}

double klinger_get(const KlingerState *s) {
    return s->value;
}
