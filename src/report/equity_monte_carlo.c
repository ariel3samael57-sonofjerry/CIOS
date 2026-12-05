#include <stdint.h>

/* paper-only equity curve Monte-Carlo report generator */
void equity_mc_report(const uint64_t *backtest_equity, size_t n,
                      uint32_t runs, uint64_t *out_curves) {
    if (!backtest_equity || !n || !runs || !out_curves) return;
    for (uint32_t r = 0; r < runs; r++) {
        uint64_t eq = backtest_equity[0];
        for (size_t i = 0; i < n; i++) {
            /* bootstrap sample from existing backtest deltas only */
            size_t j = (r + i) % n;
            eq += (backtest_equity[j] > backtest_equity[(j+n-1)%n])
                ? (backtest_equity[j] - backtest_equity[(j+n-1)%n])
                : 0;
            out_curves[r*n + i] = eq;
        }
    }
}
