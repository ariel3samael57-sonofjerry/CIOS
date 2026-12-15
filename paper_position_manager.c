#include <stdint.h>

double simulate_partial_profit(double entry_price, double current_price, double fraction) {
    if (fraction <= 0.0 || fraction > 1.0 || current_price <= entry_price) {
        return 0.0;
    }
    return (current_price - entry_price) * fraction;
}
#include <stdint.h>

uint64_t paper_scale_partial(uint64_t pos_size, uint64_t unrealized) {
    if (unrealized > (pos_size / 2)) {
        return pos_size / 4;
    }
    if (unrealized > (pos_size / 4)) {
        return pos_size / 8;
    }
    return 0;
}

/* paper-only partial profit scaling */
int32_t paper_partial_scale(int32_t pos, int32_t profit_pct) {
    if (profit_pct <= 0) return pos;
    int32_t scale = (profit_pct > 50) ? 50 : profit_pct;
    return (pos * scale) / 100;
}
