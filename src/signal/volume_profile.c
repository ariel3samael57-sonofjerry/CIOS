#include <stdint.h>

int volume_profile_filter(uint64_t vol_at_level, uint64_t avg_vol, uint64_t threshold) {
    if (vol_at_level == 0 || avg_vol == 0) return 0;
    uint64_t ratio = (vol_at_level * 100) / avg_vol;
    return ratio >= threshold ? 1 : 0;
}
