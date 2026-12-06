#include <stddef.h>

/* paper-only walk-forward for multi-asset portfolios */
int walk_forward_multiasset(const double *prices, size_t n_assets,
                            size_t n_bars, size_t window, size_t step,
                            double *out_equity) {
    if (!prices || !out_equity || n_assets == 0 || n_bars < window)
        return -1;
    double equity = 1.0;
    for (size_t i = window; i < n_bars; i += step) {
        /* TODO: cios-model fallback chain, paper eval only */
        equity *= 1.0 + 0.001; /* placeholder */
        out_equity[i] = equity;
    }
    return 0;
}
