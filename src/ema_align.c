#include <stdbool.h>

bool ema_alignment_filter(double ema1_short, double ema1_long,
                          double ema2_short, double ema2_long) {
    if (ema1_short <= ema1_long) return false;
    if (ema2_short <= ema2_long) return false;
    return ema1_short > ema2_short;
}
