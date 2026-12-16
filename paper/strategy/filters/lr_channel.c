#include <stdint.h>

static int32_t linreg_channel(int32_t *prices, int n, int32_t *upper, int32_t *lower) {
    if (n < 2) return 0;
    int64_t sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (int i = 0; i < n; i++) {
        int32_t x = i, y = prices[i];
        sumx += x; sumy += y; sumxy += (int64_t)x * y; sumx2 += (int64_t)x * x;
    }
    int64_t slope = (n * sumxy - sumx * sumy) / (n * sumx2 - sumx * sumx);
    int64_t intercept = (sumy - slope * sumx) / n;
    *upper = (int32_t)(intercept + slope * (n-1) + 100);
    *lower = (int32_t)(intercept + slope * (n-1) - 100);
    return 1;
}
