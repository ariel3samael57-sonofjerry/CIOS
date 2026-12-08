#include <stddef.h>
void paper_drawdown_hist(const double *equity, size_t n, unsigned *bins, size_t nbins) {
    if (!equity || !bins || n < 2 || nbins == 0) return;
    double peak = equity[0]; size_t dur = 0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) { peak = equity[i]; dur = 0; }
        else { ++dur; if (dur < nbins) ++bins[dur]; }
    }
}
