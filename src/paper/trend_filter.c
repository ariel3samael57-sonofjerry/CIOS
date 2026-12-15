#include <stdint.h>

int dual_ma_ribbon(uint32_t short_ma, uint32_t long_ma) {
    if (short_ma > long_ma) return 1;
    if (short_ma < long_ma) return -1;
    return 0;
}
