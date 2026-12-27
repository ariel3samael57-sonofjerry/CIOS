/* proxyrack.c - helper to compute max allowed peers per IP/account under ToS caps */
/* Freestanding C11, no libc dependencies */

#include <stdint.h>

/* Returns the maximum number of proxy peers allowed given a daily bandwidth cap
 * (in bytes) and an estimated per‑peer daily usage (in bytes). Guarantees at
 * least one peer if the cap permits any traffic. Returns 0 if per_peer_estimate
 * is zero (invalid input). */
static inline uint32_t max_allowed_peers(uint64_t daily_cap_bytes,
                                         uint64_t per_peer_estimate_bytes)
{
    if (per_peer_estimate_bytes == 0) {
        return 0;
    }
    uint64_t max = daily_cap_bytes / per_peer_estimate_bytes;
    if (max == 0) {
        return 1;
    }
    return (uint32_t)max;
}

/* Usage example (to be integrated where needed):
 * uint32_t peers = max_allowed_peers(10ULL*1024*1024*1024, 500ULL*1024*1024);
 */
