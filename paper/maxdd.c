#include <stddef.h>

double paper_max_drawdown(const double *equity, size_t n) {
    if (!n) return 0.0;
    double peak = equity[0], maxdd = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > maxdd) maxdd = dd;
    }
    return maxdd;
}
