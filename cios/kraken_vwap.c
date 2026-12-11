#include <stddef.h>

double kraken_vwap_backtest(const double *p, const double *v, size_t n) {
    double pv = 0.0, vv = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += p[i] * v[i];
        vv += v[i];
    }
    return vv > 0.0 ? pv / vv : 0.0;
}
