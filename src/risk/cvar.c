#include <stddef.h>

static double cvar_tail(const double *returns, size_t n, double alpha) {
    if (!returns || n == 0 || alpha <= 0.0 || alpha >= 1.0) return 0.0;
    size_t k = (size_t)(alpha * n);
    if (k == 0) k = 1;
    double sum = 0.0;
    for (size_t i = 0; i < k; i++) {
        double minv = returns[i];
        size_t minj = i;
        for (size_t j = i + 1; j < n; j++) {
            if (returns[j] < minv) { minv = returns[j]; minj = j; }
        }
        sum += minv;
        if (minj != i) { double t = returns[i]; returns[i] = returns[minj]; returns[minj] = t; }
    }
    return -sum / k;
}

double cvar_tail(double *sorted_returns, size_t n, double alpha) {
    if (!sorted_returns || n == 0 || alpha <= 0.0 || alpha >= 1.0) return 0.0;
    size_t k = (size_t)(n * alpha);
    if (k == 0) k = 1;
    double sum = 0.0;
    for (size_t i = 0; i < k; ++i) sum += sorted_returns[i];
    return -sum / (double)k;
}
