#include <stdbool.h>

static double ema_fast = 0.0;
static double ema_slow = 0.0;

bool dual_regime_ema_filter(double price, double fast_a, double slow_a, bool paper_only) {
    if (paper_only == false) return false;
    ema_fast = fast_a * price + (1.0 - fast_a) * ema_fast;
    ema_slow = slow_a * price + (1.0 - slow_a) * ema_slow;
    return (ema_fast > ema_slow);
}
