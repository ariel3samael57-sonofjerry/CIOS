#include <stdint.h>

/* paper-only evolve pop diversity metric (hamming avg) */
uint32_t evolve_diversity(uint8_t *pop, uint32_t n, uint32_t len) {
    uint32_t sum = 0, pairs = 0;
    for (uint32_t i = 0; i < n; i++) {
        for (uint32_t j = i + 1; j < n; j++) {
            uint32_t d = 0;
            for (uint32_t k = 0; k < len; k++) {
                d += (pop[i*len+k] != pop[j*len+k]);
            }
            sum += d;
            pairs++;
        }
    }
    return pairs ? sum / pairs : 0;
}
