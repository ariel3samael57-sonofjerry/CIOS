#include <stddef.h>

double rolling_profit_factor(const double *returns, size_t len, size_t window) {
    if (window == 0 || len < window) return 0.0;
    double gp = 0.0, gl = 0.0;
    for (size_t i = len - window; i < len; ++i) {
        if (returns[i] > 0) gp += returns[i];
        else gl -= returns[i];
    }
    if (gl == 0.0) return gp > 0 ? 1e9 : 0.0;
    return gp / gl;
}
