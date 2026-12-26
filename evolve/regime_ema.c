#include <stdint.h>

static double ema_fast = 0.0;
static double ema_slow = 0.0;

int regime_filter(double price) {
    if (ema_fast == 0.0) ema_fast = price;
    if (ema_slow == 0.0) ema_slow = price;
    ema_fast = 0.1 * price + 0.9 * ema_fast;
    ema_slow = 0.05 * price + 0.95 * ema_slow;
    return ema_fast > ema_slow ? 1 : -1;
}
