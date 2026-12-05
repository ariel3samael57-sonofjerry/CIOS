#include <stdint.h>

/* session-based volume profile for paper krakenbot replay */
uint64_t cios_vp_session(uint64_t *ticks, size_t n, uint64_t session_start) {
    uint64_t vol = 0;
    for (size_t i = 0; i < n; i++) {
        if (ticks[i] >= session_start) vol += 1; /* placeholder */
    }
    return vol;
}
