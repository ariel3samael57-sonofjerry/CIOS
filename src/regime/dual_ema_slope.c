#include <stdint.h>

static inline double ema_update(double prev, double price, double alpha) {
    return prev + alpha * (price - prev);
}

int regime_dual_ema_slope(double price, double *ema_fast, double *ema_slow,
                          double alpha_f, double alpha_s, double thresh) {
    *ema_fast = ema_update(*ema_fast, price, alpha_f);
    *ema_slow = ema_update(*ema_slow, price, alpha_s);
    double slope_f = *ema_fast - price;
    double slope_s = *ema_slow - price;
    if (slope_f > thresh && slope_s > thresh) return 1;
    if (slope_f < -thresh && slope_s < -thresh) return -1;
    return 0;
}
