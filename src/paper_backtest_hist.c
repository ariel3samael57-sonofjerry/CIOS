#include <stdint.h>

void generate_trade_distribution_histograms(uint32_t *bins, uint32_t n_bins, const int32_t *trades, uint32_t n_trades) {
    for (uint32_t i = 0; i < n_bins; i++) bins[i] = 0;
    for (uint32_t i = 0; i < n_trades; i++) {
        int32_t v = trades[i];
        if (v < 0) v = -v;
        uint32_t b = (uint32_t)(v % (int32_t)n_bins);
        bins[b]++;
    }
}
