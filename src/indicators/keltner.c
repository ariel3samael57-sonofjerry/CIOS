#include <stdint.h>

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
