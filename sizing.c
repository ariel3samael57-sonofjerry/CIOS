#include <stdint.h>

uint64_t paper_size_variants(uint64_t equity, uint64_t risk_pct, uint64_t max_leverage) {
    if (risk_pct > 100) risk_pct = 100;
    if (max_leverage == 0) max_leverage = 1;
    uint64_t base = (equity * risk_pct) / 100;
    if (base > equity / max_leverage) base = equity / max_leverage;
    return base;
}
