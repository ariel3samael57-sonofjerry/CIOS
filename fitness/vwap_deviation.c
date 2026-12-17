#include <stddef.h>

double paper_fitness_vwap_dev(const double *p, const double *v, size_t n) {
    if (!p || !v || n == 0) return 0.0;
    double pv = 0.0, vv = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += p[i] * v[i];
        vv += v[i];
    }
    double vwap = vv > 0.0 ? pv / vv : 0.0;
    double dev = 0.0;
    for (size_t i = 0; i < n; i++) dev += (p[i] - vwap) * v[i];
    return vv > 0.0 ? dev / vv : 0.0;
}
#include <stddef.h>

double vwap_deviation(const double *prices, const double *volumes, size_t n) {
    if (!prices || !volumes || n == 0) return 0.0;
    double sum_pv = 0.0, sum_v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum_pv += prices[i] * volumes[i];
        sum_v += volumes[i];
    }
    if (sum_v == 0.0) return 0.0;
    double vwap = sum_pv / sum_v;
    double sum_sq = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double d = prices[i] - vwap;
        sum_sq += d * d * volumes[i];
    }
    return sum_sq / sum_v;
}
double vwap_deviation(const double *prices, const double *volumes, unsigned n) {
    double pv = 0.0, v = 0.0;
    for (unsigned i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    double vwap = v > 0.0 ? pv / v : 0.0;
    double dev = 0.0;
    for (unsigned i = 0; i < n; i++) dev += (prices[i] - vwap) * volumes[i];
    return v > 0.0 ? dev / v : 0.0;
}
