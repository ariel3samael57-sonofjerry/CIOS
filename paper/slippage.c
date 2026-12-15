#include <stdint.h>

/* paper-only slippage model */
int64_t apply_slippage(int64_t qty, int64_t price, uint32_t bps) {
    if (qty == 0) return 0;
    int64_t slip = (price * (int64_t)bps) / 10000;
    if (qty > 0) return price + slip;
    return price - slip;
}
