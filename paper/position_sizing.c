#include <stdint.h>

/* paper leverage cap simulator; equity in sat, returns capped size */
uint64_t cios_paper_position_size(uint64_t equity, uint32_t lev_cap_bps, uint32_t risk_bps) {
    if (lev_cap_bps == 0 || risk_bps == 0) return 0;
    uint64_t lev = (uint64_t)lev_cap_bps;
    uint64_t rsk = (uint64_t)risk_bps;
    uint64_t raw = equity * lev / 10000ULL * rsk / 10000ULL;
    return raw > equity * lev / 10000ULL ? equity * lev / 10000ULL : raw;
}
