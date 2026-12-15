#include <stddef.h>

double rolling_pf_weight(const double *rets, size_t n, size_t w) {
    if (!rets || n < w || w == 0) return 0.0;
    double gp = 0.0, gl = 0.0;
    for (size_t i = n - w; i < n; ++i) {
        if (rets[i] > 0.0) gp += rets[i];
        else gl -= rets[i];
    }
    if (gl == 0.0) return gp > 0.0 ? 10.0 : 0.0;
    return gp / gl;
}
