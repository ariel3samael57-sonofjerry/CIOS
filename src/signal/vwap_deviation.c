#include <stddef.h>

static int is_paper_mode(void) { return 1; }

double cios_vwap_deviation(const double *price, const double *vol, size_t n) {
    if (!is_paper_mode() || n == 0) return 0.0;
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += price[i] * vol[i];
        v += vol[i];
    }
    if (v == 0.0) return 0.0;
    double vwap = pv / v;
    double dev = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = price[i] - vwap;
        dev += d * d * vol[i];
    }
    return dev / v;
}
