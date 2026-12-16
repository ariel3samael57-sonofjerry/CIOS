#include <stdint.h>

double paper_partial_profit_scale(double realized_profit, double current_size) {
    if (realized_profit > 0.05) {
        return current_size * 0.75;
    }
    if (realized_profit > 0.10) {
        return current_size * 0.50;
    }
    return current_size;
}

uint64_t paper_partial_profit_scale(uint64_t pos_size, uint64_t fill_pct, uint64_t price) {
    if (fill_pct == 0 || fill_pct > 100) return 0;
    uint64_t scaled = (pos_size * fill_pct) / 100;
    return (scaled * price) / 10000; /* basis-point sim */
}
