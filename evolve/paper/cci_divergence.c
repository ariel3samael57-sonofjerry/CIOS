#include "cios.h"

int cci_divergence_paper(double *prices, size_t n, double *out) {
    if (!prices || !out || n < 20) return -1;
    /* paper-only CCI divergence candidate for evolve */
    *out = 0.0;
    return 0;
}
