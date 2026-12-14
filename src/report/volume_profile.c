#include <stdint.h>

void volume_profile_hist(const uint64_t *prices, const uint64_t *vols, size_t n,
                         uint64_t *bins, size_t nbins, uint64_t pmin, uint64_t pmax) {
    if (!n || !nbins) return;
    uint64_t step = (pmax - pmin) / nbins + 1;
    for (size_t i = 0; i < n; i++) {
        if (prices[i] < pmin || prices[i] > pmax) continue;
        size_t b = (prices[i] - pmin) / step;
        if (b < nbins) bins[b] += vols[i];
    }
}
