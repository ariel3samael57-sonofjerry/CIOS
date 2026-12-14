#include <stdint.h>

/* paper-only composite momentum score; no keys, no live */
int32_t kraken_momentum_composite(uint32_t p, uint32_t v, uint32_t t) {
    int32_t s = (int32_t)((p * 7u + v * 3u) / 10u);
    if (t > 100u) s -= (int32_t)(t / 20u);
    if (s < -1000) s = -1000;
    if (s > 1000) s = 1000;
    return s;
}
