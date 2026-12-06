#include <stdint.h>

/* paper-only kelly variant: f = p - q/b, clamped [0,1] */
uint32_t paper_kelly(uint32_t p, uint32_t q, uint32_t b) {
    if (b == 0) return 0;
    int64_t f = (int64_t)p - ((int64_t)q * 1000) / b;
    if (f < 0) f = 0;
    if (f > 1000) f = 1000;
    return (uint32_t)f;
}
