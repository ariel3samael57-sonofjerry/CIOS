#include <stdint.h>

/* paper-only order book imbalance simulator for krakenbot */
int32_t imbalance_sim(uint64_t bids, uint64_t asks) {
    if (bids == 0 && asks == 0) return 0;
    return (int32_t)((bids - asks) * 1000 / (bids + asks));
}
