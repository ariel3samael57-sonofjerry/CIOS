#include <stddef.h>

/* paper-only CVaR tail-risk for krakenbot fitness */
double cvar_tail_risk(const double *returns, size_t n, double alpha) {
    if (!returns || n == 0 || alpha <= 0.0 || alpha >= 1.0)
        return 0.0;
    /* simple worst-tail mean (paper metric only) */
    size_t k = (size_t)(n * alpha);
    if (k == 0) k = 1;
    double sum = 0.0;
    for (size_t i = 0; i < k && i < n; ++i) {
        double minv = returns[i];
        for (size_t j = i + 1; j < n; ++j) {
            if (returns[j] < minv) {
                double t = minv; minv = returns[j]; returns[j] = t;
            }
        }
        sum += minv;
    }
    return sum / k;
}
