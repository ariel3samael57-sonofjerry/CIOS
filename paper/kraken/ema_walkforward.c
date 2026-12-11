#include <stdint.h>

int walkforward_ema_slope(double *prices, size_t n, double *thresh, size_t m) {
    if (!prices || !thresh || n < 2 || m == 0) return -1;
    for (size_t i = 1; i < n && i-1 < m; i++) {
        double slope = prices[i] - prices[i-1];
        if (slope > thresh[i-1]) return 1;
        if (slope < -thresh[i-1]) return -1;
    }
    return 0;
}
