#include <math.h>
#include <string.h>

typedef struct {
    double *data;
    size_t rows;
    size_t cols;
} Matrix;

int cios_compute_correlation(const double *returns, size_t n_assets, size_t n_periods, double *out_corr) {
    if (n_assets == 0 || n_periods == 0 || !returns || !out_corr) return -1;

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
