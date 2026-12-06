#include <math.h>

/* multi-timeframe regime filter: Hurst exponent (paper only) */
double regime_hurst(const double *series, int n) {
    if (n < 8) return 0.5;
    double mean = 0.0;
    for (int i = 0; i < n; i++) mean += series[i];
    mean /= n;
    double adj = 0.0, rs = 0.0, dev = 0.0;
    for (int i = 0; i < n; i++) {
        dev += series[i] - mean;
        if (dev > rs) rs = dev;
        if (dev < adj) adj = dev;
    }
    return (rs - adj) / (mean != 0.0 ? mean : 1.0);
}
