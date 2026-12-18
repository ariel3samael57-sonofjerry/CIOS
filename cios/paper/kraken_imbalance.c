#include <stdint.h>

int32_t predict_imbalance(const int32_t *bids, const int32_t *asks, size_t n) {
    int64_t imb = 0;
    for (size_t i = 0; i < n; i++) imb += (int64_t)bids[i] - asks[i];
    return (int32_t)(imb > 0 ? 1 : imb < 0 ? -1 : 0);
}
