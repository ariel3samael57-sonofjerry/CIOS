#include <stddef.h>

double kraken_rolling_omega(const double *returns, size_t n, double thresh) {
    double above = 0.0, below = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double d = returns[i] - thresh;
        if (d > 0.0) above += d;
        else below -= d;
    }
    return below > 0.0 ? above / below : 0.0;
}
