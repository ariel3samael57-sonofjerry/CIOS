#include <stdint.h>

double vwap(const double *price, const double *vol, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += price[i] * vol[i];
        v += vol[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}
#include <stddef.h>

double paper_vwap(const double *p, const double *v, size_t n) {
    double sp = 0.0, sv = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sp += p[i] * v[i];
        sv += v[i];
    }
    return sv > 0.0 ? sp / sv : 0.0;
}
double paper_vwap(const double *p, const double *v, int n) {
    double pv = 0.0, vv = 0.0;
    for (int i = 0; i < n; i++) {
        pv += p[i] * v[i];
        vv += v[i];
    }
    return vv > 0.0 ? pv / vv : 0.0;
}
