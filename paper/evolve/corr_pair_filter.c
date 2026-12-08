#include <math.h>

/* correlation-based pair filter for paper evolve */
int corr_pair_filter(const double *returns_a, const double *returns_b, int len, double thresh) {
    double mean_a = 0.0, mean_b = 0.0, cov = 0.0, var_a = 0.0, var_b = 0.0;
    for (int i = 0; i < len; i++) {
        mean_a += returns_a[i];
        mean_b += returns_b[i];
    }
    mean_a /= len; mean_b /= len;
    for (int i = 0; i < len; i++) {
        double da = returns_a[i] - mean_a, db = returns_b[i] - mean_b;
        cov += da * db; var_a += da * da; var_b += db * db;
    }
    double corr = cov / (sqrt(var_a) * sqrt(var_b));
    return (corr > thresh) ? 1 : 0;
}
