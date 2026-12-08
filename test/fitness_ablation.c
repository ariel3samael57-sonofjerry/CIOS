#include "test.h"

int test_fitness_ablation(void) {
    /* paper-only weighting variant unit tests */
    if (weight_ablate(0.5, 0.1) != 0.45) return 1;
    if (weight_ablate(1.0, 0.0) != 1.0) return 1;
    return 0;
}

TEST(fitness_ablation, test_fitness_ablation);
