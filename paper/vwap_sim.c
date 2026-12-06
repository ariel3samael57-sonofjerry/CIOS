#include <stdint.h>

/* paper-only VWAP simulator for position sizing */
static inline uint64_t vwap_sim(const uint64_t *px, const uint64_t *vol, size_t n)
{
    uint64_t num = 0, den = 0;
    for (size_t i = 0; i < n; i++) {
        num += px[i] * vol[i];
        den += vol[i];
    }
    return den ? num / den : 0;
}
