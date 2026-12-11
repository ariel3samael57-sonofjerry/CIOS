#include <stddef.h>

double cvar_tail(double *sorted_returns, size_t n, double alpha) {
    if (!sorted_returns || n == 0 || alpha <= 0.0 || alpha >= 1.0) return 0.0;
    size_t k = (size_t)(n * alpha);
    if (k == 0) k = 1;
    double sum = 0.0;
    for (size_t i = 0; i < k; ++i) sum += sorted_returns[i];
    return -sum / (double)k;
}
