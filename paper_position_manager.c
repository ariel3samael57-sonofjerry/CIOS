#include <stdint.h>

/* paper-only partial profit scaling */
int32_t paper_partial_scale(int32_t pos, int32_t profit_pct) {
    if (profit_pct <= 0) return pos;
    int32_t scale = (profit_pct > 50) ? 50 : profit_pct;
    return (pos * scale) / 100;
}
