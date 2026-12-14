#include <stdint.h>

uint32_t kraken_dynamic_leverage(double realized_vol) {
    if (realized_vol > 0.04) return 1;
    if (realized_vol > 0.02) return 2;
    return 5;
}
