#include <stdint.h>

double mc_permutation_test(const double *series, size_t n, size_t iters) {
    if (!series || n < 2 || iters == 0) return 0.0;
    double orig = 0.0;
    for (size_t i = 1; i < n; i++) orig += series[i] - series[i-1];
    size_t better = 0;
    for (size_t k = 0; k < iters; k++) {
        double perm = 0.0;
        for (size_t i = 1; i < n; i++) {
            double d = series[i] - series[i-1];
            perm += (k & 1) ? -d : d;
        }
        if (perm >= orig) better++;
    }
    return (double)better / (double)iters;
}
