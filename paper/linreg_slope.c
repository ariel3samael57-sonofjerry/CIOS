#include <stddef.h>

double paper_linear_regression_slope(const double *x, const double *y, size_t n) {
    if (n < 2) return 0.0;
    double sum_x = 0.0, sum_y = 0.0, sum_xy = 0.0, sum_xx = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum_x += x[i];
        sum_y += y[i];
        sum_xy += x[i] * y[i];
        sum_xx += x[i] * x[i];
    }
    double denom = n * sum_xx - sum_x * sum_x;
    if (denom == 0.0) return 0.0;
    return (n * sum_xy - sum_x * sum_y) / denom;
}
