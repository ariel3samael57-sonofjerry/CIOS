#include <stdint.h>

void generate_fat_tail(uint64_t *out, size_t n, uint64_t seed) {
    uint64_t s = seed;
    for (size_t i = 0; i < n; i++) {
        s = s * 6364136223846793005ULL + 1;
        uint64_t r = (s >> 32) & 0xFFFF;
        out[i] = (r > 65000) ? (r * 100) : r;
    }
}
