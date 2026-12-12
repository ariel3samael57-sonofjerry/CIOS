#include <stddef.h>

static int cmp_double(const void *a, const void *b) {
    double da = *(const double *)a, db = *(const double *)b;
    return (da > db) - (da < db);
}

double momentum_percentile_rank(double *mom, size_t n, double val) {
    if (!mom || n == 0) return 0.0;
    /* simple rank without libc qsort for freestanding */
    size_t below = 0;
    for (size_t i = 0; i < n; i++) if (mom[i] < val) below++;
    return (double)below / (double)n;
}
