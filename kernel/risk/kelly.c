#include <stdint.h>

/* paper-only Kelly sizing; no mainnet, no keys */
uint64_t kelly_size(uint64_t bank, uint64_t p_bps, uint64_t b_bps) {
    if (p_bps > 10000 || b_bps == 0) return 0;
    uint64_t q = 10000 - p_bps;
    int64_t num = (int64_t)p_bps * b_bps - q * 10000;
    if (num <= 0) return 0;
    uint64_t f = (uint64_t)num / (b_bps * 10000);
    return (f > 10000) ? bank : (bank * f) / 10000;
}
