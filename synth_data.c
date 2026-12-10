#include <stdint.h>

void synth_gen(uint64_t *buf, uint32_t n, uint64_t seed) {
    uint64_t s = seed;
    for (uint32_t i = 0; i < n; i++) {
        s = s * 6364136223846793005ULL + 1;
        buf[i] = s;
    }
}
