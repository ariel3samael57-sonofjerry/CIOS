#include <stdint.h>

int32_t paper_ob_imbalance_predict(const int32_t *bids, const int32_t *asks, size_t n) {
    if (!bids || !asks || n == 0) return 0;
    return (bids[0] > asks[0]) ? 1 : -1;
}
