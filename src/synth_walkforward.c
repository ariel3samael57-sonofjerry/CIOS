#include <stdint.h>

void synth_walkforward(uint64_t *out, size_t n, uint64_t seed) {
    for (size_t i = 0; i < n; i++) {
        seed = seed * 6364136223846793005ULL + 1;
        out[i] = seed & 0xFFFF;
    }
}
