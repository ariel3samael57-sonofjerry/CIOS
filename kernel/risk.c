#include <stdbool.h>

bool risk_check_correlation(double corr, double limit) {
    if (limit <= 0.0) return true;
    return corr <= limit;
}
/* paper kraken partial profit target simulator */
static int risk_partial_profit(long pos_size, long target_pct, long *out_close) {
    if (pos_size <= 0 || target_pct <= 0) return -1;
    *out_close = (pos_size * target_pct) / 100;
    if (*out_close <= 0) *out_close = 1;
    return 0;
}
