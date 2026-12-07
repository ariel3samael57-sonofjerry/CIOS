#include <stdint.h>

/* paper-only: no mainnet, no keys, no live */
static double rolling_max_dd(const double *equity, size_t n, size_t win) {
    if (!equity || n < 2 || win < 2) return 0.0;
    double peak = equity[0];
    double max_dd = 0.0;
    for (size_t i = 1; i < n && i < win; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

int evolve_risk_guard(const double *eq, size_t len) {
    return rolling_max_dd(eq, len, 64) < 0.2; /* constraint */
}
