#include "kernel/evolve_optimizer.h"

#define FP_ONE (1 << 16)

int test_evolve_sgd_step(void) {
    struct evolve_hyperparams hp;
    hp.mutation_rate = FP_ONE / 10;   /* 0.10 */
    hp.fitness_weight = FP_ONE;       /* 1.00 */

    /* Downhill gradient with lr = 0.5 */
    int32_t grad_m = FP_ONE / 20;     /* 0.05 */
    int32_t grad_w = -FP_ONE / 10;    /* -0.10 */
    int32_t lr = FP_ONE / 2;          /* 0.50 */

    evolve_sgd_step(&hp, grad_m, grad_w, lr);

    /* delta_m = 0.05 * 0.50 = 0.025 -> new rate = 0.075 */
    int32_t expected_rate = (FP_ONE / 10) - (FP_ONE * 25 / 1000);
    /* delta_w = -0.10 * 0.50 = -0.05 -> new weight = 1.05 */
    int32_t expected_weight = FP_ONE + (FP_ONE * 5 / 100);

    if (hp.mutation_rate != expected_rate) {
        return 1;
    }
    if (hp.fitness_weight != expected_weight) {
        return 2;
    }

    /* Verify clamping limits */
    evolve_sgd_step(&hp, FP_ONE * 100, -FP_ONE * 100, FP_ONE);
    if (hp.mutation_rate < (FP_ONE / 100)) {
        return 3;
    }
    if (hp.fitness_weight > (FP_ONE * 5)) {
        return 4;
    }

    return 0;
}

int main(void) { return test_evolve_sgd_step(); }
