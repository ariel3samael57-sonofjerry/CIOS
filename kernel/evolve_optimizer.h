#ifndef CIOS_EVOLVE_OPTIMIZER_H
#define CIOS_EVOLVE_OPTIMIZER_H

typedef signed int int32_t;

struct evolve_hyperparams {
    int32_t mutation_rate;   /* Q16.16 */
    int32_t fitness_weight;  /* Q16.16 */
};

void evolve_sgd_step(struct evolve_hyperparams *hp,
                     int32_t grad_mutation,
                     int32_t grad_weight,
                     int32_t lr);

int test_evolve_sgd_step(void);

#endif /* CIOS_EVOLVE_OPTIMIZER_H */
