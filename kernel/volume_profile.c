// Volume Profile analysis module for paper backtests
// Computes aggregated volume per price bin.
// No external dependencies; works in freestanding environment.

typedef struct {
    double price;
    uint64_t volume;
} vp_tick_t;

typedef struct {
    double price_low;
    double price_high;
    uint64_t volume;
} vp_bin_t;

// Compute volume profile.
// ticks: array of price/volume data points.
// n_ticks: number of ticks.
// price_min, price_max: price range to cover.
// n_bins: number of bins (must be >0).
// out_bins: pre-allocated array of n_bins elements; will be filled.
void vp_compute(const vp_tick_t *ticks, size_t n_ticks,
                double price_min, double price_max, size_t n_bins,
                vp_bin_t *out_bins)
{
    if (n_bins == 0 || price_max <= price_min) {
        return;
    }
    double bin_width = (price_max - price_min) / (double)n_bins;
    // Initialize bins
    for (size_t i = 0; i < n_bins; ++i) {
        out_bins[i].price_low = price_min + i * bin_width;
        out_bins[i].price_high = out_bins[i].price_low + bin_width;
        out_bins[i].volume = 0;
    }
    // Aggregate volumes
    for (size_t i = 0; i < n_ticks; ++i) {
        double p = ticks[i].price;
        if (p < price_min || p >= price_max) {
            continue;
        }
        size_t idx = (size_t)((p - price_min) / bin_width);
        if (idx >= n_bins) {
            idx = n_bins - 1;
        }
        out_bins[idx].volume += ticks[i].volume;
    }
}

