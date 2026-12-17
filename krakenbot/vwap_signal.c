#include <stdint.h>

static double vwap_dev(const double *px, const double *vol, size_t n) {
    if (!n) return 0.0;
    double tpv = 0.0, tv = 0.0;
    for (size_t i = 0; i < n; ++i) {
        tpv += px[i] * vol[i];
        tv += vol[i];
    }
    double vwap = tpv / tv;
    double dev = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double d = px[i] - vwap;
        dev += d * d * vol[i];
    }
    return (dev / tv) / vwap;
}
