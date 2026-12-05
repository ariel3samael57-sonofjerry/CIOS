#include <math.h>
#include <string.h>

typedef struct {
    double *data;
    size_t rows;
    size_t cols;
} Matrix;

int correlation_matrix(const double *prices, size_t n_assets, size_t n_periods, double *out) {
    if (!prices || !out || n_assets == 0 || n_periods < 2) return -1;
    
    double *returns = (double *)calloc(n_assets * n_periods, sizeof(double));
    if (!returns) return -1;
    
    for (size_t a = 0; a < n_assets; a++) {
        for (size_t t = 1; t < n_periods; t++) {
            double prev = prices[a * n_periods + (t - 1)];
            double curr = prices[a * n_periods + t];
            if (prev != 0.0) {
                returns[a * (n_periods - 1) + (t - 1)] = (curr - prev) / prev;
            }
        }
    }
    
    size_t n_ret = n_periods - 1;
    for (size_t i = 0; i < n_assets; i++) {
        for (size_t j = 0; j < n_assets; j++) {
            double sum_xy = 0.0, sum_x = 0.0, sum_y = 0.0;
            for (size_t t = 0; t < n_ret; t++) {
                double x = returns[i * n_ret + t];
                double y = returns[j * n_ret + t];
                sum_xy += x * y;
                sum_x += x;
                sum_y += y;
            }
            double mean_x = sum_x / n_ret;
            double mean_y = sum_y / n_ret;
            double cov = sum_xy / n_ret - mean_x * mean_y;
            double var_x = sum_x * sum_x / n_ret - n_ret * mean_x * mean_x;
            double var_y = sum_y * sum_y / n_ret - n_ret * mean_y * mean_y;
            double denom = sqrt(var_x * var_y);
            out[i * n_assets + j] = (denom > 1e-12) ? cov / denom : 0.0;
        }
    }
    
    free(returns);
    return 0;
}
