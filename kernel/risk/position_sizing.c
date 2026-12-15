#include <stdint.h>

/* paper-only fixed-fractional risk sizing */
uint64_t cios_risk_position_size(uint64_t equity, uint64_t risk_frac,
                                 uint64_t entry, uint64_t stop) {
    if (stop >= entry || risk_frac == 0 || equity == 0)
        return 0;
    uint64_t risk_per_unit = entry - stop;
    uint64_t risk_amount = (equity * risk_frac) / 10000;
    return risk_amount / risk_per_unit;
}
