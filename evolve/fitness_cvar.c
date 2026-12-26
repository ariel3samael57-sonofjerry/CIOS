#include <stddef.h>

double cvar_tail_risk(double *losses, size_t n, double alpha) {
    if (!losses || n == 0 || alpha <= 0.0 || alpha >= 1.0) return 0.0;
    /* minimal sort + avg tail for paper evolve fitness */
    for (size_t i = 1; i < n; i++) {
        double key = losses[i];
        size_t j = i;
        while (j > 0 && losses[j-1] > key) { losses[j] = losses[j-1]; j--; }
        losses[j] = key;
    }
    size_t k = (size_t)(n * alpha);
    if (k == 0) k = 1;
    double sum = 0.0;
    for (size_t i = n - k; i < n; i++) sum += losses[i];
    return sum / k;
}
