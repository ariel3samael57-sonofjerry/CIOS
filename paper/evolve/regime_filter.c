#include "dual_ema.h"

int regime_filter_adx_persist(double adx_slope, int persist_len) {
    static int count = 0;
    if (adx_slope > 0.1) count++; else count = 0;
    return count >= persist_len;
}
