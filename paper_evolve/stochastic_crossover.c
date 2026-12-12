#include "evolve.h"

void stochastic_crossover(uint64_t *a, uint64_t *b, size_t n, uint32_t seed) {
    for (size_t i = 0; i < n; i++) {
        uint32_t r = (seed = seed * 1103515245 + 12345) >> 16;
        if (r & 1) { uint64_t t = a[i]; a[i] = b[i]; b[i] = t; }
    }
}
