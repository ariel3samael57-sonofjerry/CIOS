#include "paper_performance.h"

double calculate_expectancy(const double *outcomes, const double *probabilities, size_t count) {
    if (count == 0 || outcomes == NULL || probabilities == NULL) {
        return 0.0;
    }

    double exp = 0.0;
    for (size_t i = 0; i < count; ++i) {
        exp += outcomes[i] * probabilities[i];
    }
    return exp;
}
