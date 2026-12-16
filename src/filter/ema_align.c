#include <stdbool.h>

/* multi-timeframe EMA alignment for paper backtests only */
bool cios_ema_align(int tf_short, int tf_long, double ema_s, double ema_l) {
    if (tf_short >= tf_long) return false;
    if (ema_s <= 0.0 || ema_l <= 0.0) return false;
    return ema_s > ema_l;
}
