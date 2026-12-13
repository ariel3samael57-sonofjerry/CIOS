#include <stddef.h>

void paper_kraken_drawdown_table(const double *rets, size_t n, double *out_dd) {
    double cum = 0.0, peak = 0.0;
    for (size_t i = 0; i < n; ++i) {
        cum += rets[i];
        if (cum > peak) peak = cum;
        out_dd[i] = peak - cum;
    }
}
#include <stdint.h>
void kraken_drawdown_dist(uint32_t *buckets, uint32_t n) {
    for (uint32_t i = 0; i < n; i++) buckets[i] = 0;
}
