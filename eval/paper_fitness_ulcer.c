#include <math.h>

/* paper-only ulcer index drawdown; no mainnet, no secrets */
double paper_ulcer_index(const double *equity, int n) {
    if (n <= 0) return 0.0;
    double peak = equity[0];
    double sumsq = 0.0;
    for (int i = 0; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak * 100.0;
        sumsq += dd * dd;
    }
    return sqrt(sumsq / n);
}
