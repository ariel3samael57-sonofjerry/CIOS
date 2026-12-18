#include "fitness.h"

uint32_t cios_fitness_compute(const cios_fitness_inputs_t *in,
                              const cios_fitness_weights_t *w)
{
    uint64_t wr = (uint64_t)in->win_rate_bps * w->win_rate_weight_bps;
    uint64_t pf = (uint64_t)in->profit_factor_bps * w->profit_factor_weight_bps;
    uint64_t sum = wr + pf;
    return (uint32_t)(sum / 10000);
}
