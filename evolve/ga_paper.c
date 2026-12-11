#include <stdint.h>

static uint32_t fitness(const uint32_t *strat, int len) {
    uint32_t s = 0;
    for (int i = 0; i < len; i++) s += strat[i] * (i + 1);
    return s;
}

void ga_evolve(uint32_t *pop, int popsz, int len, int gens) {
    for (int g = 0; g < gens; g++) {
        uint32_t best = 0;
        int bi = 0;
        for (int i = 0; i < popsz; i++) {
            uint32_t f = fitness(&pop[i * len], len);
            if (f > best) { best = f; bi = i; }
        }
        for (int i = 0; i < popsz; i++) if (i != bi)
            for (int j = 0; j < len; j++) pop[i * len + j] = pop[bi * len + j];
    }
}
