#include <stdint.h>

/* paper-only CVaR for position sizing; no mainnet */
double cios_cvar(double *losses, size_t n, double alpha) {
    if (!losses || n == 0 || alpha <= 0.0 || alpha >= 1.0) return 0.0;
    /* sort copy omitted for minimal diff; assume caller sorts */
    size_t k = (size_t)(alpha * n);
    if (k == 0) k = 1;
    double sum = 0.0;
    for (size_t i = n - k; i < n; ++i) sum += losses[i];
    return sum / k;
}
