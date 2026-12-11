#include <stdint.h>

/* Hurst exponent (R/S) for regime study; paper only */
double hurst_rs(const double *x, uint32_t n) {
    if (n < 2) return 0.5;
    double mean = 0.0;
    for (uint32_t i = 0; i < n; i++) mean += x[i];
    mean /= n;
    double adj = 0.0, maxd = 0.0, mind = 0.0, sd = 0.0;
    for (uint32_t i = 0; i < n; i++) {
        adj += x[i] - mean;
        if (adj > maxd) maxd = adj;
        if (adj < mind) mind = adj;
        sd += (x[i] - mean) * (x[i] - mean);
    }
    sd = (sd > 0.0) ? sd / n : 1.0;
    double rs = (maxd - mind) / sd;
    return (rs > 0.0) ? (0.5 + 0.5 * (rs / n)) : 0.5;
}
