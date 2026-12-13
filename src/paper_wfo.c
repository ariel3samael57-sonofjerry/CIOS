#include <stdint.h>

static int32_t walk_forward_optimize(const int32_t *prices, int32_t n, int32_t window) {
    int32_t best = 0;
    for (int32_t i = 0; i + window < n; i += window / 2) {
        int32_t sum = 0;
        for (int32_t j = i; j < i + window && j < n; ++j) sum += prices[j];
        if (sum > best) best = sum;
    }
    return best;
}
