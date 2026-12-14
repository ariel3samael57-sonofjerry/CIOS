#include <stdint.h>

/* paper-only ATR position scaler */
uint32_t atr_position_size(uint32_t risk_usd, uint32_t atr, uint32_t mult) {
    if (atr == 0 || mult == 0) return 0;
    uint64_t denom = (uint64_t)atr * mult;
    if (denom > risk_usd) return 0;
    return (uint32_t)(risk_usd / denom);
}
