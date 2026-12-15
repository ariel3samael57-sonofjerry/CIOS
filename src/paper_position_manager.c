#include <stdint.h>

uint64_t paper_partial_profit_scale(uint64_t pos_size, uint64_t fill_pct, uint64_t price) {
    if (fill_pct == 0 || fill_pct > 100) return 0;
    uint64_t scaled = (pos_size * fill_pct) / 100;
    return (scaled * price) / 10000; /* basis-point sim */
}
