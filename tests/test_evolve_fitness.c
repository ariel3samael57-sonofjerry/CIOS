#include "kernel/evolve_fitness.h"

static int test_fitness_calculation(void)
{
    /* profit_factor = 2.0 (20000), max_dd = 20% (2000), sharpe = 1.5 (15000) */
    int64_t pf = 20000;
    int64_t dd = 2000;
    int64_t sharpe = 15000;
    int64_t w_pf = 5000;
    int64_t w_sharpe = 5000;

    /* adjusted_pf = 20000 * (10000 - 2000) / 10000 = 16000 */
    /* fitness = (16000 * 5000 + 15000 * 5000) / 10000 = 15500 */
    int64_t score = compute_multi_objective_fitness(pf, dd, sharpe, w_pf, w_sharpe);
    if (score != 15500) {
        return 1;
    }

    /* 100% drawdown should return 0 */
    if (compute_multi_objective_fitness(pf, FITNESS_SCALE, sharpe, w_pf, w_sharpe) != 0) {
        return 2;
    }

    /* Negative or zero profit factor should return 0 */
    if (compute_multi_objective_fitness(0, dd, sharpe, w_pf, w_sharpe) != 0) {
        return 3;
    }

    return 0;
}

int main(void)
{
    if (test_fitness_calculation() != 0) {
        return 1;
    }
    return 0;
}
