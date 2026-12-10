#include <stdint.h>

uint64_t cios_risk_atr_size(uint64_t equity, uint64_t atr, uint64_t target_bps) {
    if (atr == 0) return 0;
    uint64_t risk = (equity * target_bps) / 10000;
    return risk / atr;
}
