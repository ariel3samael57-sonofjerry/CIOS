#include <stdint.h>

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
