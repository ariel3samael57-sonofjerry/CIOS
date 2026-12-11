double cios_risk_size(double vol, double equity) {
    if (vol <= 0.0) return 0.0;
    double pct = 0.01 / vol;
    if (pct > 0.05) pct = 0.05;
    return equity * pct;
}
#include <stdint.h>

static inline uint64_t corr_adj_exposure(uint64_t base, uint64_t corr) {
    return (base * (10000 - corr)) / 10000;
}
