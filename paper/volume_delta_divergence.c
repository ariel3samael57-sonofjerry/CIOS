#include <stdint.h>

int32_t volume_delta_divergence(int64_t vol_delta, int64_t price_delta) {
    if (vol_delta > 0 && price_delta < 0) return 1;
    if (vol_delta < 0 && price_delta > 0) return -1;
    return 0;
}

int paper_indicator_evolve(const int64_t *vol, const int64_t *price, size_t n) {
    if (n < 2) return 0;
    int64_t vd = vol[n-1] - vol[n-2];
    int64_t pd = price[n-1] - price[n-2];
    return volume_delta_divergence(vd, pd);
}
