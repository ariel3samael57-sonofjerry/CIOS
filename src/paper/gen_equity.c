#include <stdint.h>

void gen_equity_curve(uint64_t *curve, size_t n, uint64_t seed) {
    uint64_t s = seed;
    for (size_t i = 0; i < n; i++) {
        s = s * 6364136223846793005ULL + 1;
        curve[i] = 1000000ULL + (s % 500000ULL);
    }
}
