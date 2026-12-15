double cios_risk_size(double vol, double equity) {
    if (vol <= 0.0) return 0.0;
uint64_t position_size(uint64_t equity, uint64_t risk_bps) {
    if (risk_bps > 100) risk_bps = 100;
    return (equity * risk_bps) / 10000;
}

    double pct = 0.01 / vol;
    if (pct > 0.05) pct = 0.05;
    return equity * pct;
}
#include <stdint.h>

static inline uint64_t corr_adj_exposure(uint64_t base, uint64_t corr) {
    return (base * (10000 - corr)) / 10000;
}
