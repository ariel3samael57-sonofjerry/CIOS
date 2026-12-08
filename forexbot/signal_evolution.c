#include <stdint.h>

typedef struct { uint32_t signals[8]; } formula_t;
    /* genetic search for composite formulas */

static uint32_t eval_formula(const formula_t *f, const uint32_t *inputs) {
    uint32_t r = 0;
    for (int i = 0; i < 8; i++) r ^= (f->signals[i] & inputs[i]);
    return r;
}

void genetic_search(formula_t *pop, uint32_t pop_size, const uint32_t *market) {
    for (uint32_t g = 0; g < 32; g++) {
        for (uint32_t i = 0; i < pop_size; i++) {
            pop[i].signals[g % 8] = (pop[i].signals[g % 8] ^ market[g % 8]) & 0xFF;
        }
    }
}
