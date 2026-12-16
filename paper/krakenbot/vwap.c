/* paper-only VWAP filter for krakenbot backtests */
static double vwap(const double *p, const double *v, unsigned n) {
    double sp = 0, sv = 0;
    for (unsigned i = 0; i < n; ++i) {
        sp += p[i] * v[i];
        sv += v[i];
    }
    return sv > 0 ? sp / sv : 0;
}
/* paper-only VWAP for backtest reports */
double cios_vwap(const double *price, const double *vol, int n) {
    double num = 0.0, den = 0.0;
    for (int i = 0; i < n; i++) {
        num += price[i] * vol[i];
        den += vol[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
#include <stdint.h>

static double vwap_sim(const double *px, const double *vol, size_t n) {
    double num = 0.0, den = 0.0;
    for (size_t i = 0; i < n; i++) {
        num += px[i] * vol[i];
        den += vol[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
#include <stdint.h>

static double vwap_sum_pv;
static double vwap_sum_v;

void vwap_reset(void) {
    vwap_sum_pv = 0.0;
    vwap_sum_v = 0.0;
}

void vwap_add(double price, double volume) {
    vwap_sum_pv += price * volume;
    vwap_sum_v += volume;
}

double vwap_get(void) {
    return vwap_sum_v > 0.0 ? vwap_sum_pv / vwap_sum_v : 0.0;
}
#include <stddef.h>

double vwap_sim(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, vsum = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += prices[i] * volumes[i];
        vsum += volumes[i];
    }
    return vsum > 0.0 ? pv / vsum : 0.0;
}
