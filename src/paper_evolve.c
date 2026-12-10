#include <stdint.h>

static double risk_parity_weight(double *risks, size_t n, double alpha) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += risks[i] * alpha;
    return (n > 0) ? s / n : 0.0;
}

static double weighted_fitness(double base, double pf) {
    return base * pf_weight(pf);
}
