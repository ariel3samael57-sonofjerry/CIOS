#include <stdbool.h>

bool ema_slope_confluence_check(int ht_slope, int lt_slope) {
    if (ht_slope > 0 && lt_slope > 0) return true;
    return false;
}
