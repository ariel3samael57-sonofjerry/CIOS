#include <stdint.h>

int32_t cios_kraken_imbalance(int64_t bids, int64_t asks) {
    if (bids + asks == 0) return 0;
    return (int32_t)(((bids - asks) * 10000) / (bids + asks));
}
