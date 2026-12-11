#include <stdint.h>

uint32_t kraken_embargo_period(uint32_t window, uint32_t purge) {
    if (window == 0) return 0;
    uint32_t e = (window + purge) / 2;
    return e < 1 ? 1 : e;
}
