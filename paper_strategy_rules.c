#include "cios.h"

static int slope_filter(double *prices, size_t n, double min_slope) {
    if (n < 2) return 0;
    double sum_x = 0, sum_y = 0, sum_xy = 0, sum_xx = 0;
    for (size_t i = 0; i < n; i++) {
        sum_x += i; sum_y += prices[i]; sum_xy += i * prices[i]; sum_xx += i * i;
    }
    double slope = (n * sum_xy - sum_x * sum_y) / (n * sum_xx - sum_x * sum_x);
    return slope >= min_slope;
}
