/* Paper-only pairwise return correlation for simulated risk limits. */
#include <math.h>
#include <stdlib.h>
#include <string.h>

#include "paper_correlation.h"

typedef struct {
    double *data;
    size_t rows;
    size_t cols;
} Matrix;

int cios_compute_correlation(const double *returns, size_t n_assets, size_t n_periods, double *out_corr) {
    /* Sample (n - 1) statistics need at least two periods. */
    if (n_assets == 0 || n_periods < 2 || !returns || !out_corr) return -1;

    double *means = (double *)calloc(n_assets, sizeof(double));
    if (!means) return -1;

    for (size_t a = 0; a < n_assets; a++) {
        double sum = 0.0;
        for (size_t t = 0; t < n_periods; t++) {
            sum += returns[t * n_assets + a];
        }
        means[a] = sum / (double)n_periods;
    }

    for (size_t i = 0; i < n_assets; i++) {
        for (size_t j = i; j < n_assets; j++) {
            double cov = 0.0;
            double var_i = 0.0;
            double var_j = 0.0;

            for (size_t t = 0; t < n_periods; t++) {
                double di = returns[t * n_assets + i] - means[i];
                double dj = returns[t * n_assets + j] - means[j];
                cov += di * dj;
                var_i += di * di;
                var_j += dj * dj;
            }

            cov /= (double)(n_periods - 1);
            var_i /= (double)(n_periods - 1);
            var_j /= (double)(n_periods - 1);

            double corr = (var_i > 0.0 && var_j > 0.0) ? cov / sqrt(var_i * var_j) : 0.0;
            out_corr[i * n_assets + j] = corr;
            out_corr[j * n_assets + i] = corr;
        }
    }

    free(means);
    return 0;
}

int cios_correlation_limit_breached(const double *corr, size_t n_assets, double limit,
                                    size_t *out_i, size_t *out_j) {
    if (!corr || n_assets == 0 || !(limit >= 0.0)) return -1;
    double worst = -1.0;
    int breached = 0;
    for (size_t i = 0; i < n_assets; i++) {
        for (size_t j = i + 1; j < n_assets; j++) {
            double c = fabs(corr[i * n_assets + j]);
            if (c > limit && c > worst) {
                worst = c;
                breached = 1;
                if (out_i) *out_i = i;
                if (out_j) *out_j = j;
            }
        }
    }
    return breached;
}
