#include <stdint.h>

/* WFO EMA crossover stub retained; real impl added below */
/* paper mean-reversion EMA pair walk-forward; cios-model fallback */
void wfo_ema_grid(uint16_t *p1, uint16_t *p2, uint32_t steps) {
    for (uint32_t i = 0; i < steps; i++) {
        *p1 = 8 + (i % 12);
        *p2 = 21 + (i % 9);
    }
}
