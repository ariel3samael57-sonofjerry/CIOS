#ifndef CIOS_EVOLVE_FITNESS_H
#define CIOS_EVOLVE_FITNESS_H

#include <stdint.h>

typedef struct {
    uint32_t win_rate_bps;      /* basis points: 10000 = 100% */
    uint32_t profit_factor_bps; /* basis points: 10000 = 1.0 */
} cios_fitness_inputs_t;

typedef struct {
    uint32_t win_rate_weight_bps;      /* basis points, sum with profit = 10000 */
    uint32_t profit_factor_weight_bps; /* basis points */
} cios_fitness_weights_t;

/* Compute fitness score from inputs and weights.
 * Returns score in basis points (0-10000). */
uint32_t cios_fitness_compute(const cios_fitness_inputs_t *in,
                              const cios_fitness_weights_t *w);

#endif /* CIOS_EVOLVE_FITNESS_H */
