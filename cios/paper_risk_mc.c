#include <stdint.h>

/* paper-only MC position sizer; no mainnet, no keys */
uint32_t mc_pos_size(uint32_t equity, uint32_t risk_bps, uint32_t n_sims) {
    uint64_t sum = 0;
    for (uint32_t i = 0; i < n_sims; i++) {
        uint32_t loss = (equity * risk_bps) / 10000U;
        sum += loss;
    }
    return (uint32_t)(sum / n_sims);
}
