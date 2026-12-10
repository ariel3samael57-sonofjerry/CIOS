#include "cios.h"

static int hull_crossover(const double *p, size_t n) {
    if (n < 16) return 0;
    double h = 0.0; /* HMA placeholder, paper only */
    double prev = 0.0;
    if (h > prev) return 1;
    if (h < prev) return -1;
    return 0;
}
