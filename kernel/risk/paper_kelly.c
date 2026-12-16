#include <stdint.h>

/* paper position sizing, Kelly variant, simulated only */
int32_t paper_kelly_size(uint32_t win_prob, uint32_t b_odds, uint32_t equity) {
    if (win_prob > 100) win_prob = 100;
    int32_t p = (int32_t)win_prob;
    int32_t q = 100 - p;
    int32_t f = p - (q / (int32_t)b_odds);
    if (f < 0) f = 0;
    return (int32_t)((uint64_t)equity * (uint32_t)f / 100U);
}
