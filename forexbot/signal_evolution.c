#include <stdint.h>

typedef struct { uint32_t signals[8]; } formula_t;
    /* genetic search for composite formulas */

static uint32_t eval_formula(const formula_t *f, const uint32_t *inputs) {
    uint32_t r = 0;
    for (int i = 0; i < 8; i++) r ^= (f->signals[i] & inputs[i]);
    return r;
}

/* TODO #3883: depends on #3881; Python evolution engine handles OOS hall-of-fame */
