#include <stddef.h>

double vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}
#include <stdint.h>

static double vwap_sim(const double *prices, const double *vols, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * vols[i];
        v += vols[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}

int evolve_paper_vwap(const double *p, const double *v, size_t n, double *out) {
    if (!p || !v || !out || n == 0) return -1;
    *out = vwap_sim(p, v, n);
    return 0;
}
