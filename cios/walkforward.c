#include <stdint.h>
static inline uint64_t wfo_scale(uint64_t equity, uint64_t winrate, uint64_t dd) {
    uint64_t base = equity / 100;
    if (winrate > 55 && dd < 20) return base * 2;
    if (winrate > 45 && dd < 30) return base;
    return base / 2;
}
