double cios_vwap(const double *p, const double *v, unsigned n) {
double vwap_sim(const double *p, const double *v, int n) {
    double pv = 0.0, vv = 0.0;
    for (int i = 0; i < n; ++i) {
        pv += p[i] * v[i];
        vv += v[i];
    }
    return vv > 0.0 ? pv / vv : 0.0;
}
    double pv = 0.0, vv = 0.0;
    for (unsigned i = 0; i < n; i++) {
        pv += p[i] * v[i];
        vv += v[i];
    }
    return vv > 0.0 ? pv / vv : 0.0;
}
#include <stddef.h>

double vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}

double krakenbot_vwap(const double *p, const double *v, size_t n) {
    double pv = 0.0, vv = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += p[i] * v[i];
        vv += v[i];
    }
    return vv > 0.0 ? pv / vv : 0.0;
}
#include <stdint.h>

typedef struct {
    double sum_pv;
    double sum_v;
    int64_t count;
} VwapState;

void vwap_init(VwapState *s) {
    s->sum_pv = 0.0;
    s->sum_v = 0.0;
    s->count = 0;
}

void vwap_update(VwapState *s, double price, double volume) {
    if (volume <= 0.0) return;
    s->sum_pv += price * volume;
    s->sum_v += volume;
    s->count++;
}

double vwap_get(const VwapState *s) {
    if (s->sum_v <= 0.0) return 0.0;
    return s->sum_pv / s->sum_v;
}

void vwap_reset(VwapState *s) {
    vwap_init(s);
}

/* Paper-only: no network, no keys, no mainnet. */
int vwap_paper_check(const VwapState *s, double current_price) {
    double v = vwap_get(s);
    if (v <= 0.0) return 0;
    /* Signal: price crosses above VWAP */
    return (current_price > v) ? 1 : 0;
}
