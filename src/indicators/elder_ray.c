#include <stdint.h>

static double ema_update(double price, double prev_ema, uint32_t period) {
    double k = 2.0 / (period + 1.0);
    return price * k + prev_ema * (1.0 - k);
}

double elder_ray_bull(double high, double ema) { return high - ema; }
double elder_ray_bear(double low, double ema) { return low - ema; }
