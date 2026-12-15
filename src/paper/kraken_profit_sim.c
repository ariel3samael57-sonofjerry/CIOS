#include <stdint.h>

/* paper-only partial profit target simulator */
int32_t kraken_partial_profit(uint32_t entry, uint32_t target, uint32_t fill, uint8_t pct) {
    if (entry == 0 || target <= entry || pct == 0 || pct > 100) return -1;
    uint32_t profit = target - entry;
    uint32_t slice = (profit * pct) / 100;
    if (fill < entry + slice) return 0;
    return 1;
}
