/* optimizer.c
 *
 * Multi‑objective fitness function for the paper optimizer.
 * Allows users to configure weighting between profit and drawdown.
 * This file is freestanding C11 and does not depend on any libc.
 */

/* Structure holding weighting coefficients.
 * profit_weight   – importance of profit (higher is better).
 * drawdown_weight – importance of drawdown (higher penalises larger drawdown).
 * Both weights should be non‑negative; typical usage normalises them so that
 * profit_weight + drawdown_weight == 1.0, but the implementation does not
 * enforce this – callers are responsible for providing sensible values.
 */
typedef struct {
    double profit_weight;
    double drawdown_weight;
} fitness_weights_t;

/* Compute a scalar fitness value from profit and drawdown using the supplied
 * weighting coefficients.  The function is pure and has no side effects.
 *
 * Parameters
 *   profit   – raw profit metric (higher is better).
 *   drawdown – raw drawdown metric (higher is worse).
 *   w        – pointer to a fitness_weights_t structure; must not be NULL.
 *
 * Returns
 *   A double representing the weighted fitness.  The formula is:
 *       fitness = profit * w->profit_weight - drawdown * w->drawdown_weight;
 *
 *   Positive fitness values indicate a favourable trade‑off; negative values
 *   indicate the drawdown penalty outweighs profit.
 */
static inline double compute_fitness(double profit,
                                     double drawdown,
                                     const fitness_weights_t *w)
{
    /* Guard against NULL pointer – in freestanding environments we cannot
     * abort, so we simply return 0.0 which is a neutral fitness. */
    if (w == ((void*)0)) {
        return 0.0;
    }

    return profit * w->profit_weight - drawdown * w->drawdown_weight;
}

/* Example usage (not compiled into the kernel):
 *
 *   fitness_weights_t w = { .profit_weight = 0.7, .drawdown_weight = 0.3 };
 *   double f = compute_fitness(12.5, 4.2, &w);
 *
 * The optimizer can call compute_fitness for each candidate solution and
 * select the one with the highest returned value.
 */

/* Export symbol for external linkage if needed. */
__attribute__((visibility("default")))
double optimizer_fitness(double profit, double drawdown,
                         double profit_weight, double drawdown_weight)
{
    fitness_weights_t w = { profit_weight, drawdown_weight };
    return compute_fitness(profit, drawdown, &w);
}
