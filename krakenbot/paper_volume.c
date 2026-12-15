#include <stdint.h>

uint64_t session_volume_weight(uint64_t vol, uint64_t sess) {
    if (sess == 0) return vol;
    return (vol * 100) / sess;
}
