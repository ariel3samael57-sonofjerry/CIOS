#include <stdint.h>

/* paper-only linear regression slope filter for evolve regime */
static int32_t slope_filter(const int32_t *y, size_t n) {
    if (n < 2) return 0;
    int64_t sum_x = 0, sum_y = 0, sum_xy = 0, sum_xx = 0;
    for (size_t i = 0; i < n; i++) {
        int32_t x = (int32_t)i;
        sum_x += x;
        sum_y += y[i];
        sum_xy += (int64_t)x * y[i];
        sum_xx += (int64_t)x * x;
    }
    int64_t num = n * sum_xy - sum_x * sum_y;
    int64_t den = n * sum_xx - sum_x * sum_x;
    return (den == 0) ? 0 : (int32_t)(num / den);
}
