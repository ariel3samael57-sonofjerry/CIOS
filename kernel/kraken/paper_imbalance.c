#include <stdint.h>

/* paper-only simulated order-book imbalance filter */
int32_t kraken_paper_imbalance(const int32_t *bids, const int32_t *asks, uint32_t n) {
    if (!bids || !asks || n == 0) return 0;
    int64_t bid_sum = 0, ask_sum = 0;
    for (uint32_t i = 0; i < n; i++) {
        bid_sum += bids[i];
        ask_sum += asks[i];
    }
    int64_t diff = bid_sum - ask_sum;
    if (diff > 100000) return 1;
    if (diff < -100000) return -1;
    return 0;
}
