static uint64_t pop_diversity(const uint8_t *pop, size_t n) {
    uint64_t sum = 0;
    for (size_t i = 0; i < n; i++)
        for (size_t j = i + 1; j < n; j++)
            sum += __builtin_popcountll(pop[i] ^ pop[j]);
    return sum / (n ? n : 1);
}
#include <stdint.h>

uint32_t evolve_pop_diversity(const uint8_t *pop, size_t n) {
    uint32_t d = 0;
    for (size_t i = 0; i < n; i++) {
        for (size_t j = i + 1; j < n; j++) {
            d += __builtin_popcount(pop[i] ^ pop[j]);
        }
    }
    return d / (n ? n * (n - 1) / 2 : 1);
}
