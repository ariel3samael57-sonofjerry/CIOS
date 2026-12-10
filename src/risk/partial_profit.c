#include <stdint.h>

uint64_t cios_partial_profit_sim(uint64_t pos_size, uint64_t pct, uint64_t entry_px, uint64_t cur_px) {
    if (pct == 0 || pct > 100 || pos_size == 0) return 0;
    uint64_t profit = (cur_px > entry_px) ? (cur_px - entry_px) * pos_size : 0;
    return (profit * pct) / 100;
}
