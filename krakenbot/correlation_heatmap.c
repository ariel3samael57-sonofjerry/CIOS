#include <stddef.h>

void cios_heatmap_corr(const double *returns, size_t n_strats, size_t n_obs, double *out) {
    for (size_t i = 0; i < n_strats; ++i) {
        for (size_t j = 0; j < n_strats; ++j) {
            double sum = 0.0, sum_i = 0.0, sum_j = 0.0, sum_ii = 0.0, sum_jj = 0.0;
            for (size_t k = 0; k < n_obs; ++k) {
                double ri = returns[i * n_obs + k];
                double rj = returns[j * n_obs + k];
                sum += ri * rj; sum_i += ri; sum_j += rj;
                sum_ii += ri * ri; sum_jj += rj * rj;
            }
            double cov = sum / n_obs - (sum_i / n_obs) * (sum_j / n_obs);
            double den = (sum_ii / n_obs - (sum_i / n_obs)*(sum_i / n_obs)) *
                         (sum_jj / n_obs - (sum_j / n_obs)*(sum_j / n_obs));
            out[i * n_strats + j] = den > 0.0 ? cov / den : 0.0;
        }
    }
}
