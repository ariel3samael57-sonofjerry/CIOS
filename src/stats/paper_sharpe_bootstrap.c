#include <stdint.h>

/* paper-only bootstrap CI for Sharpe; no secrets, no mainnet */
void paper_sharpe_bootstrap_ci(const double *rets, size_t n, double *ci_low, double *ci_high) {
    if (!rets || n < 2) { *ci_low = *ci_high = 0.0; return; }
    double mean = 0.0, var = 0.0;
    for (size_t i = 0; i < n; i++) mean += rets[i];
    mean /= n;
    for (size_t i = 0; i < n; i++) { double d = rets[i] - mean; var += d*d; }
    double sd = (var > 0.0) ? var / n : 1.0;
    double sharpe = mean / sd;
    *ci_low = sharpe - 1.96 * sd; *ci_high = sharpe + 1.96 * sd;
}
