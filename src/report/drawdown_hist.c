#include <stdint.h>

void drawdown_duration_hist(const int32_t *equity, size_t n, uint32_t *bins, size_t nbins) {
    if (!equity || !bins || n < 2 || nbins == 0) return;
    int32_t peak = equity[0];
    size_t dur = 0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) {
            peak = equity[i];
            dur = 0;
        } else {
            ++dur;
            if (dur < nbins) ++bins[dur];
            else ++bins[nbins-1];
        }
    }
}
