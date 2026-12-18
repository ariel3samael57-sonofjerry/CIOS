#include <stdint.h>

uint64_t kraken_session_volume_filter(uint64_t vol, int paper_only) {
    if (!paper_only)
        return 0;
    if (vol == 0)
        return 0;
    return vol;
}
