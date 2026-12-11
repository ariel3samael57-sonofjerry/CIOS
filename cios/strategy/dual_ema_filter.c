#include <stdint.h>

static double ema_update(double price, double prev, double alpha) {
    return alpha * price + (1.0 - alpha) * prev;
}

int dual_ema_filter(double price, double *ema_short, double *ema_long,
                    double alpha_s, double alpha_l, int *signal) {
    if (!ema_short || !ema_long || !signal) return -1;
    *ema_short = ema_update(price, *ema_short, alpha_s);
    *ema_long = ema_update(price, *ema_long, alpha_l);
    *signal = (*ema_short > *ema_long) ? 1 : -1;
    return 0;
}
