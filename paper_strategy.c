#include <stddef.h>

double paper_slope_filter(const double *prices, size_t n, double threshold) {
    if (n < 2) return 0.0;
    double sum_x = 0.0, sum_y = 0.0, sum_xy = 0.0, sum_xx = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double x = (double)i;
        double y = prices[i];
        sum_x += x;
        sum_y += y;
        sum_xy += x * y;
        sum_xx += x * x;
    }
    double denom = n * sum_xx - sum_x * sum_x;
    if (denom == 0.0) return 0.0;
    double slope = (n * sum_xy - sum_x * sum_y) / denom;
    return (slope > threshold || slope < -threshold) ? slope : 0.0;
}
