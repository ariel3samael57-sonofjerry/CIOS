#include <stdint.h>

static double cvar_weight(double* returns, size_t n, double alpha) {
    if (!returns || n == 0 || alpha <= 0.0 || alpha >= 1.0) return 0.0;
    /* sort ascending (tail at start) */
    for (size_t i = 0; i < n - 1; i++)
        for (size_t j = i + 1; j < n; j++)
            if (returns[j] < returns[i]) {
                double t = returns[i]; returns[i] = returns[j]; returns[j] = t;
            }
    size_t k = (size_t)(alpha * n);
    if (k == 0) k = 1;
    double sum = 0.0;
    for (size_t i = 0; i < k; i++) sum += returns[i];
    return -sum / k; /* positive risk weight */
}
