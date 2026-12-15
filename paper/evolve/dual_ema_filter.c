#include <stdint.h>

static double ema(double prev, double price, double alpha) {
    return prev * (1.0 - alpha) + price * alpha;
}

double dual_timeframe_ema_filter(double price, double tf1_alpha, double tf2_alpha, double *state1, double *state2) {
    if (*state1 == 0.0) *state1 = price;
    if (*state2 == 0.0) *state2 = price;
    *state1 = ema(*state1, price, tf1_alpha);
    *state2 = ema(*state2, price, tf2_alpha);
    return (*state1 > *state2) ? 1.0 : -1.0;
}
