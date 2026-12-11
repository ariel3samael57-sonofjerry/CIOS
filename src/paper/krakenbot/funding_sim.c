#include <stdint.h>

/* paper-only funding rate impact on positions */
int64_t krakenbot_funding_impact(int64_t pos_size, int64_t rate_bps) {
    if (pos_size == 0 || rate_bps == 0) return 0;
    int64_t impact = (pos_size * rate_bps) / 10000;
    if (pos_size < 0) impact = -impact;
    return impact;
}
