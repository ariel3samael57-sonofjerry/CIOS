#include <stdint.h>

uint64_t krakenbot_sim_slippage(uint64_t base_price, int32_t bps, int32_t side) {
    if (bps < 0) bps = 0;
    if (bps > 10000) bps = 10000;
    uint64_t adj = (uint64_t)base_price * (uint64_t)(10000 + (side > 0 ? bps : -bps));
    return adj / 10000ULL;
}
