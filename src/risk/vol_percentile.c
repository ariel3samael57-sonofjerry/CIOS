#include <stdint.h>

/* Paper Kraken: adaptive size by vol percentile (paper only) */
uint64_t kraken_vol_scale(uint64_t base_size, uint32_t vol_pct) {
    if (vol_pct > 80) return base_size / 4;
    if (vol_pct > 60) return base_size / 2;
    if (vol_pct > 40) return base_size;
    return base_size * 2;
}
