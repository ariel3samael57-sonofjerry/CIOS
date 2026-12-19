/* Freestanding C11: paper fitness with turnover penalty term */

typedef long long int64_t;
typedef unsigned long long uint64_t;

struct paper_fitness_params {
    int64_t gross_pnl;
    uint64_t turnover;
    uint64_t turnover_cost_bps;
    uint64_t scale_base;
};

/*
 * Computes net paper fitness:
 * fitness = gross_pnl - (turnover * turnover_cost_bps) / scale_base
 */
int64_t paper_compute_fitness(const struct paper_fitness_params *params)
{
    if (!params) {
        return 0;
    }

    uint64_t base = params->scale_base;
    if (base == 0) {
        base = 10000; /* default 10,000 bps = 100% */
    }

    uint64_t penalty = 0;
    if (params->turnover > 0 && params->turnover_cost_bps > 0) {
        penalty = (params->turnover * params->turnover_cost_bps) / base;
    }

    if (penalty > 0x7fffffffffffffffULL) {
        penalty = 0x7fffffffffffffffULL;
    }

    return params->gross_pnl - (int64_t)penalty;
}
