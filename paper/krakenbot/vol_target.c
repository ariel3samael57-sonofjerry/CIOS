#include <stdint.h>

/* paper-only volatility targeting position sizing */
uint64_t cios_vol_target(uint64_t capital, uint64_t realized_vol, uint64_t target_vol) {
    if (realized_vol == 0) return 0;
    return (capital * target_vol) / realized_vol;
}
