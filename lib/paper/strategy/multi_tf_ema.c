#include <stdbool.h>

bool multi_timeframe_ema_alignment(int short_ema, int mid_ema, int long_ema) {
    if (short_ema > mid_ema && mid_ema > long_ema) return true;
    if (short_ema < mid_ema && mid_ema < long_ema) return true;
    return false;
}
