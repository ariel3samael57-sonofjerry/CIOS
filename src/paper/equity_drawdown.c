#include <stdint.h>

int32_t equity_drawdown_report(const int32_t *equity, uint32_t n) {
    if (!equity || n < 2) return 0;
    int32_t peak = equity[0];
    int32_t max_dd = 0;
    for (uint32_t i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        int32_t dd = peak - equity[i];
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

double equity_curve_drawdown(const double *equity, size_t n) {
    if (!equity || n == 0) return 0.0;
    double peak = equity[0], dd = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double d = (peak - equity[i]) / peak;
        if (d > dd) dd = d;
    }
    return dd;
}
