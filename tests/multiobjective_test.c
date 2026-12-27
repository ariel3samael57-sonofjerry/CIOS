#include <assert.h>
#include "multiobjective.h"

/* Simple test for weighting, normalization, and Pareto front extraction */
int main(void) {
    /* Example fitness vectors for three individuals across two objectives */
    double fitness[3][2] = {
        {1.0, 4.0},
        {2.0, 3.0},
        {3.0, 2.0}
    };

    /* Weights for the two objectives */
    double weights[2] = {0.6, 0.4};

    /* Expected weighted sum for each individual */
    double expected_weighted[3] = {
        1.0 * 0.6 + 4.0 * 0.4,
        2.0 * 0.6 + 3.0 * 0.4,
        3.0 * 0.6 + 2.0 * 0.4
    };

    /* Compute weighted sums using the library function */
    double weighted[3];
    for (int i = 0; i < 3; ++i) {
        weighted[i] = mo_weighted_sum(fitness[i], weights, 2);
        assert(weighted[i] == expected_weighted[i]);
    }

    /* Normalize the fitness vectors */
    double normalized[3][2];
    mo_normalize_fitness(fitness, normalized, 3, 2);

    /* Verify that each objective is scaled to [0,1] */
    for (int j = 0; j < 2; ++j) {
        double min = fitness[0][j];
        double max = fitness[0][j];
        for (int i = 1; i < 3; ++i) {
            if (fitness[i][j] < min) min = fitness[i][j];
            if (fitness[i][j] > max) max = fitness[i][j];
        }
        for (int i = 0; i < 3; ++i) {
            double expected = (fitness[i][j] - min) / (max - min);
            assert(normalized[i][j] == expected);
        }
    }

    /* Extract Pareto front indices */
    int pareto_indices[3];
    int pareto_count = mo_pareto_front(fitness, 3, 2, pareto_indices);

    /* In this simple dataset, the first and third individuals are non‑dominated */
    assert(pareto_count == 2);
    assert((pareto_indices[0] == 0 && pareto_indices[1] == 2) ||
           (pareto_indices[0] == 2 && pareto_indices[1] == 0));

    return 0;
}

