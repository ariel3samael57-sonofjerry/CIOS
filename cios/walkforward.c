#include <stdint.h>
static inline uint64_t wfo_scale(uint64_t equity, uint64_t winrate, uint64_t dd) {
uint32_t wf_position_size(uint32_t eq, uint32_t rp, uint32_t win) {
    uint32_t s = (eq * rp) / 100;
    if (win > 0 && s > eq / win) s = eq / win;
    return s;
}

    uint64_t base = equity / 100;
    if (winrate > 55 && dd < 20) return base * 2;
    if (winrate > 45 && dd < 30) return base;
    return base / 2;
}
