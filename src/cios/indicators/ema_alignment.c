#include <stdint.h>

double multi_timeframe_ema_alignment_score(double ema_short, double ema_mid, double ema_long) {
    if (ema_short > ema_mid && ema_mid > ema_long) return 1.0;
    if (ema_short < ema_mid && ema_mid < ema_long) return -1.0;
    return 0.0;
}
