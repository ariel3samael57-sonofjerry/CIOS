#include <stdint.h>

static double max_dd(const double *equity, size_t n) {
    double peak = equity[0], dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double d = (peak - equity[i]) / peak;
        if (d > dd) dd = d;
    }
    return dd;
}

double cios_rolling_calmar(const double *ret, size_t n, size_t win) {
    if (n < win) return 0.0;
    double ann = 0.0;
    for (size_t i = n - win; i < n; i++) ann += ret[i];
    double dd = max_dd(ret + n - win, win);
    return dd > 0.0 ? (ann * 252.0 / win) / dd : 0.0;
}
