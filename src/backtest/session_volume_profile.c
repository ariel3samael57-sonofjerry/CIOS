#include <stdint.h>

int32_t session_volume_profile_filter(uint64_t session_vol, uint64_t profile_mean, uint32_t threshold) {
    if (session_vol == 0 || profile_mean == 0) return 0;
    uint64_t ratio = (session_vol * 100) / profile_mean;
    return (ratio >= threshold) ? 1 : 0;
}
