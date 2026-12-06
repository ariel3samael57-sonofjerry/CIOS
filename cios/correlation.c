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
#include <math.h>
#include <string.h>

typedef struct {
    double *data;
    size_t len;
} Series;

static double mean(const double *d, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += d[i];
    return n ? s / (double)n : 0.0;
}

static double variance(const double *d, size_t n, double m) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        double diff = d[i] - m;
        s += diff * diff;
    }
    return n > 1 ? s / (double)(n - 1) : 0.0;
}

static double covariance(const double *a, const double *b, size_t n, double ma, double mb) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        s += (a[i] - ma) * (b[i] - mb);
    }
    return n > 1 ? s / (double)(n - 1) : 0.0;
}

double cios_correlation(const Series *strat, const Series *btc) {
    if (!strat || !btc || strat->len != btc->len || strat->len < 2) return 0.0;
    size_t n = strat->len;
    double ms = mean(strat->data, n);
    double mb = mean(btc->data, n);
    double vs = variance(strat->data, n, ms);
    double vb = variance(btc->data, n, mb);
    if (vs <= 0.0 || vb <= 0.0) return 0.0;
    double cov = covariance(strat->data, btc->data, n, ms, mb);
    double denom = sqrt(vs * vb);
    if (denom <= 0.0) return 0.0;
    double r = cov / denom;
    if (r > 1.0) r = 1.0;
    if (r < -1.0) r = -1.0;
    return r;
}
