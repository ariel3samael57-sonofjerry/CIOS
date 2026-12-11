#include "cios_fitness.h"

double paper_fitness_cvar(double *returns, size_t n, double alpha) {
    if (!returns || n == 0) return 0.0;
    /* tail-risk CVaR term for paper metric only */
    double sorted[n];
    for (size_t i = 0; i < n; i++) sorted[i] = returns[i];
    /* sort omitted for minimal patch; integrate in caller */
    return 0.0; /* placeholder until test_vectors extended */
}
