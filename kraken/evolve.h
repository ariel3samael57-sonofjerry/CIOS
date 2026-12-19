#ifndef CIOS_KRAKEN_EVOLVE_H
#define CIOS_KRAKEN_EVOLVE_H

#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    double sharpe;
    double max_drawdown;
    double turnover;
    double fitness;
} kraken_objectives_t;

typedef struct {
    double w_sharpe;
    double w_drawdown;
    double w_turnover;
    double turnover_penalty_k;
} kraken_weights_t;

typedef struct {
    double *params;
    size_t n_params;
    kraken_objectives_t obj;
} kraken_individual_t;

typedef struct {
    kraken_individual_t *pop;
    size_t pop_size;
    size_t n_params;
    kraken_weights_t weights;
    uint64_t seed;
} kraken_evolve_t;

int kraken_evolve_init(kraken_evolve_t *e, size_t pop_size, size_t n_params,
                       const kraken_weights_t *w, uint64_t seed);
void kraken_evolve_free(kraken_evolve_t *e);

void kraken_evaluate(kraken_evolve_t *e,
                     double (*fitness_fn)(const double *, size_t, kraken_objectives_t *));

void kraken_select(kraken_evolve_t *e, size_t n_elite);
void kraken_crossover_mutate(kraken_evolve_t *e, double mut_rate, double mut_scale);

static inline double kraken_scalar_fitness(const kraken_objectives_t *o,
                                           const kraken_weights_t *w)
{
    double sharpe_term = w->w_sharpe * o->sharpe;
    double dd_term = -w->w_drawdown * o->max_drawdown;
    double turnover_term = -w->w_turnover * o->turnover;
    double penalty = -w->turnover_penalty_k * o->turnover * o->turnover;
    return sharpe_term + dd_term + turnover_term + penalty;
}

#ifdef __cplusplus
}
#endif
#endif
