#include <stdint.h>

double cios_pf_weight(double net_profit, double gross_loss, double scale) {
    if (gross_loss <= 0.0) return net_profit * scale;
    double pf = net_profit / gross_loss;
    return (pf > 1.0 ? pf : 0.5) * net_profit * scale;
}

static inline uint32_t pf_weight(uint32_t profit, uint32_t factor) {
    return (profit * factor) >> 8;
}

uint32_t fitness_pf(uint32_t base, uint32_t pf) {
    return pf_weight(base, pf > 100 ? 120 : 80);
}
