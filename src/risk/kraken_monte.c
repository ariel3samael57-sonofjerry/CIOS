#include <stdint.h>

/* paper-only Monte-Carlo position sizing under drawdown cap */
uint32_t kraken_monte_size(uint32_t equity, uint32_t risk_bps,
                           uint32_t dd_cap_bps, uint32_t trials) {
    uint64_t pos = 0;
    for (uint32_t i = 0; i < trials; i++) {
        uint64_t sim = (uint64_t)equity * risk_bps / 10000U;
        if (sim > (uint64_t)equity * dd_cap_bps / 10000U)
            sim = (uint64_t)equity * dd_cap_bps / 10000U;
        pos += sim;
    }
    return (uint32_t)(pos / trials);
}
