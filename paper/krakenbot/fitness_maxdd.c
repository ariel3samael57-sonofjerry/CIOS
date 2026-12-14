#include <stdint.h>
double max_drawdown(const double *equity, size_t n) {
    double peak = equity[0], dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double cur = (peak - equity[i]) / peak;
        if (cur > dd) dd = cur;
    }
    return dd;
}
