#include <stdint.h>

static double vwap(const double *price, const double *vol, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += price[i] * vol[i];
        v += vol[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}
