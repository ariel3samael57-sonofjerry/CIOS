#include <stdint.h>

static int32_t imbalance_proxy(int64_t bids, int64_t asks) {
    if (bids + asks == 0) return 0;
    return (int32_t)((bids - asks) * 10000 / (bids + asks));
}

int backtest_imbalance(void) {
    int32_t major_pairs[3] = {
        imbalance_proxy(1200, 800),
        imbalance_proxy(950, 1050),
        imbalance_proxy(1100, 900)
    };
    return major_pairs[0] > 0 && major_pairs[1] < 0 && major_pairs[2] > 0;
}
