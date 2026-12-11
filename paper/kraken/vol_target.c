#include <stdint.h>

uint64_t vol_target_size(uint64_t equity, uint64_t vol, uint64_t target_vol) {
    if (vol == 0) return 0;
    uint64_t scale = (target_vol * 10000ULL) / vol;
    if (scale > 10000ULL) scale = 10000ULL;
    return (equity * scale) / 10000ULL;
}
