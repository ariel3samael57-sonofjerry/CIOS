#include <stdint.h>

/* paper-only multi-timeframe indicator fusion */
uint32_t mtf_fuse(uint32_t short_tf, uint32_t long_tf) {
    if ((short_tf & 0x1) && (long_tf & 0x1))
        return 1;
    return 0;
}
