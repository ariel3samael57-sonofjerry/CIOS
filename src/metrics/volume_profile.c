#include <stdint.h>

uint64_t volume_profile_backtest(const uint64_t *prices, const uint64_t *volumes, size_t n, uint64_t level) {
    uint64_t total = 0;
    for (size_t i = 0; i < n; i++) {
        if (prices[i] == level) total += volumes[i];
    }
    return total;
}
