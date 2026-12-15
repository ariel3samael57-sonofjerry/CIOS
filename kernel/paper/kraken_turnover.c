#include <stdint.h>

uint64_t kraken_turnover_cost(uint64_t notional, uint64_t bps) {
    if (bps == 0) return 0;
    return (notional * bps) / 10000;
}
