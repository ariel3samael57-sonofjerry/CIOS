#ifndef CIOS_EVOLVE_FITNESS_H
#define CIOS_EVOLVE_FITNESS_H

#include <stdint.h>

/* Fixed-point scale factor for fitness and metrics (1.0 = 10000) */
#define FITNESS_SCALE 10000LL

/**
 * Compute multi-objective fitness weighting by max drawdown and profit factor.
 * All metrics are represented as fixed-point integers scaled by FITNESS_SCALE.
 *
 * Formula:
 *   fitness = (profit_factor * (FITNESS_SCALE - max_drawdown) * weight_pf) / FITNESS_SCALE
 *             + (sharpe_ratio * weight_sharpe)
 *
 * Returns 0 if max_drawdown >= FITNESS_SCALE (100% drawdown) or if weights sum to 0.
 */
static inline int64_t compute_multi_objective_fitness(int64_t profit_factor,
                                                     int64_t max_drawdown,
                                                     int64_t sharpe_ratio,
                                                     int64_t weight_pf,
                                                     int64_t weight_sharpe)
{
    if (max_drawdown >= FITNESS_SCALE || profit_factor <= 0) {
        return 0;
    }

    int64_t total_weight = weight_pf + weight_sharpe;
    if (total_weight <= 0) {
        return 0;
    }

    int64_t dd_penalty = FITNESS_SCALE - max_drawdown;
    int64_t adjusted_pf = (profit_factor * dd_penalty) / FITNESS_SCALE;
    int64_t weighted_score = (adjusted_pf * weight_pf) + (sharpe_ratio * weight_sharpe);

    return weighted_score / total_weight;
}

#endif /* CIOS_EVOLVE_FITNESS_H */
