#include <stdint.h>
uint32_t paper_leverage_cap(uint32_t vol_bps) {
    if (vol_bps > 5000) return 1;
    if (vol_bps > 2000) return 3;
    return 10;
}
