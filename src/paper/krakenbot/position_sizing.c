#include <stdint.h>

/* paper krakenbot volatility-targeted position sizing */
uint64_t krakenbot_position_size(uint64_t equity, uint64_t vol, uint64_t target_vol) {
    if (vol == 0) return 0;
    uint64_t scale = (target_vol * 10000) / vol;
    if (scale > 10000) scale = 10000;
    return (equity * scale) / 10000;
}
