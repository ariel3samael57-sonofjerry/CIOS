#include <stdint.h>

static uint64_t permute_equity(uint64_t *curve, size_t n, uint32_t seed) {
    uint64_t sum = 0;
    for (size_t i = 0; i < n; i++) {
        uint32_t r = seed ^ (uint32_t)i;
        r = r * 1103515245U + 12345U;
        size_t j = r % n;
        uint64_t t = curve[i];
        curve[i] = curve[j];
        curve[j] = t;
        sum += curve[i];
    }
    return sum / n;
}
