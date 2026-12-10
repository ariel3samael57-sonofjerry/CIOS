#include <stdint.h>
uint64_t volume_weighted_trade_freq(uint64_t vol, uint64_t trades) {
    if (trades == 0) return 0;
    return (vol * 1000) / trades;
}
