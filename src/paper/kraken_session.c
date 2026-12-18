#include <stdbool.h>
static int overlap_asian_london(uint32_t t) {
    uint32_t h = (t / 3600) % 24;
    return (h >= 0 && h < 8) || (h >= 7 && h < 16);
}


/* paper-only; no mainnet, no keys, no live */
bool session_volume_profile_breakout_filter(void) {
    return false;
}
