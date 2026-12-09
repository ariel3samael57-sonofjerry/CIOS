#include <stdint.h>

/* paper-only Kraken session volume profile filter */
int32_t kraken_session_vp_filter(uint64_t vol, uint64_t sess_high, uint64_t sess_low) {
    if (sess_high == 0 || sess_low == 0) return 0;
    uint64_t range = sess_high - sess_low;
    if (range == 0) return 0;
    uint64_t ratio = (vol * 100) / range;
    return (ratio > 25 && ratio < 75) ? 1 : 0;
}
