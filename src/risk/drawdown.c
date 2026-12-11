#include <stdint.h>

/* paper-only: max drawdown duration filter */
int risk_check_drawdown_duration(uint64_t duration, uint64_t limit) {
    if (limit == 0) return 1;
    return duration <= limit;
}
