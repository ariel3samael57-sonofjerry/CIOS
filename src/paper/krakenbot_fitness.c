double drawdown_penalty(double *returns, int n, double lambda) {
    double peak = 0.0, dd = 0.0, maxdd = 0.0;
    for (int i = 0; i < n; i++) {
        peak = returns[i] > peak ? returns[i] : peak;
        dd = peak - returns[i];
        if (dd > maxdd) maxdd = dd;
    }
    return lambda * maxdd;
}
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
