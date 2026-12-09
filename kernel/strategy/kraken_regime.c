#include <stdint.h>

/* Hurst regime filter (paper, historical only) */
int regime_hurst(const double *series, size_t n) {
    if (n < 8) return 0;
    /* placeholder: caller supplies precomputed H */
    double h = series[n-1];
    return (h > 0.5) ? 1 : (h < 0.5) ? -1 : 0;
}
