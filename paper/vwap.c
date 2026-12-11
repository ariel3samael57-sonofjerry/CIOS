#include <stddef.h>

double paper_vwap(const double *prices, const double *volumes, size_t n) {
    if (!prices || !volumes || n == 0) return 0.0;
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}

double paper_vwap(const double *p, const double *v, size_t n) {
    double pv = 0.0, vv = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += p[i] * v[i];
        vv += v[i];
    }
    return vv > 0.0 ? pv / vv : 0.0;
}
double paper_vwap(const double *p, const double *v, unsigned n) {
    double pv = 0, vv = 0;
    for (unsigned i = 0; i < n; i++) {
        pv += p[i] * v[i];
        vv += v[i];
    }
    return vv ? pv / vv : 0;
}

#include <stdint.h>

static double vwap(const double *price, const double *vol, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += price[i] * vol[i];
        v += vol[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}
