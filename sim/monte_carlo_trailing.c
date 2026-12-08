#include <stdint.h>

static uint64_t xorshift64(uint64_t *s) {
    uint64_t x = *s;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    return *s = x;
}

int monte_carlo_trailing_stop(uint64_t *seed, int steps, int variants) {
    int passes = 0;
    for (int v = 0; v < variants; v++) {
        uint64_t s = *seed ^ (uint64_t)v;
        int pos = 100;
        for (int i = 0; i < steps; i++) {
            pos += (int)((xorshift64(&s) & 7) - 3);
            if (pos < 0) { passes++; break; }
        }
    }
    return passes;
}
