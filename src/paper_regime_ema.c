#include <stdint.h>

static double ema;
static uint32_t period;

double regime_ema_update(double price, uint32_t new_period) {
    if (new_period != period && new_period > 0) {
        period = new_period;
        ema = price;
    }
    double alpha = 2.0 / (period + 1);
    ema = alpha * price + (1.0 - alpha) * ema;
    return ema;
}

int regime_filter(double price) {
    double r = regime_ema_update(price, period ? period : 14);
    return (price > r) ? 1 : 0;
}
