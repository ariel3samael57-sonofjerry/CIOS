#include <stdint.h>

int hull_ma_slope_filter(double* prices, size_t len, double* slope) {
    if (len < 2) return 0;
    *slope = prices[len-1] - prices[len-2];
    return *slope > 0.0;
}
