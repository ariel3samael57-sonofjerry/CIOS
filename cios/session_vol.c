#include "cios.h"

int session_volume_filter(uint64_t ts, uint64_t vol) {
    uint32_t tod = (ts / 3600) % 24;
    if (tod < 9 || tod > 16) return 0;
    return vol > 1000 ? 1 : 0;
}
