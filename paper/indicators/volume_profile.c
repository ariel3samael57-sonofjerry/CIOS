#include <stdint.h>

void volume_profile(const uint64_t *prices, const uint64_t *volumes, size_t n,
                    uint64_t *bins, size_t nbins, uint64_t minp, uint64_t maxp) {
    if (!n || !nbins || maxp <= minp) return;
    uint64_t step = (maxp - minp) / nbins;
    if (!step) step = 1;
    for (size_t i = 0; i < n; i++) {
        if (prices[i] < minp || prices[i] > maxp) continue;
        size_t idx = (prices[i] - minp) / step;
        if (idx >= nbins) idx = nbins - 1;
        bins[idx] += volumes[i];
    }
}
