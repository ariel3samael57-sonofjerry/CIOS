#include <stdint.h>

/* paper-only krakenbot session volume filter */
uint64_t krakenbot_session_volume_filter(uint64_t session_vol, uint64_t limit) {
    if (session_vol > limit) {
        return limit;
    }
    return session_vol;
}
