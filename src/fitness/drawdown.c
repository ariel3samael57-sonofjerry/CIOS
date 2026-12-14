#include <stddef.h>

double max_drawdown_penalty(const double *equity, size_t n) {
    if (!equity || n < 2) return 0.0;
    double peak = equity[0];
    double max_dd = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd * 0.5;
}
