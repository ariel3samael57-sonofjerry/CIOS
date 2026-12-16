#include <stdint.h>

static uint32_t regime_detect(uint32_t vol) { return vol > 100 ? 1 : 0; }

uint32_t walkforward_window(uint32_t *prices, uint32_t len) {
    if (len < 10) return 10;
    uint32_t vol = 0;
    for (uint32_t i = len-10; i < len; i++) vol += prices[i];
    uint32_t r = regime_detect(vol / 10);
    return r ? 30 : 90;
}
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
