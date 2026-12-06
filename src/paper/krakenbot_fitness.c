#include <stdint.h>

static double max_drawdown(const double *equity, size_t n) {
    double peak = equity[0], dd = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double d = (peak - equity[i]) / peak;
        if (d > dd) dd = d;
    }
    return dd;
}
