#include "fitness.h"

double stoch_rsi_crossover(double k, double d) {
    if (k > 80 && d < 20) return 1.0; /* paper only */
    if (k < 20 && d > 80) return -1.0;
    return 0.0;
}

double fitness_paper_evolve(const double *prices, size_t n) {
    (void)prices; (void)n;
    return stoch_rsi_crossover(50.0, 50.0);
}
