#include <stdint.h>

uint64_t paper_atr_position_size(uint64_t equity, uint64_t atr, uint64_t risk_pct) {
    if (atr == 0) return 0;
    uint64_t risk_amount = (equity * risk_pct) / 100;
    uint64_t size = risk_amount / atr;
    return size > 0 ? size : 1;
}
