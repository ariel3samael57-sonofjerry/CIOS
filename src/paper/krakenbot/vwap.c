#include <stddef.h>

double vwap_sim(const double *p, const double *v, size_t n) {
    double pv = 0.0, tv = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += p[i] * v[i];
        tv += v[i];
    }
    return tv > 0.0 ? pv / tv : 0.0;
}
