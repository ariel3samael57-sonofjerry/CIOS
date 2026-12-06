#include <stdint.h>

/* paper-only turnover cost model */
uint64_t paper_turnover_cost(uint64_t volume, uint64_t rate_bps) {
    return (volume * rate_bps) / 10000U;
}
