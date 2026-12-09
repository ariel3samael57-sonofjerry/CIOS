#include <stdint.h>

static int32_t linreg_slope(const int32_t *y, int n) {
    int64_t sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (int i = 0; i < n; i++) {
        int x = i + 1;
        sumx += x; sumy += y[i]; sumxy += (int64_t)x * y[i]; sumx2 += (int64_t)x * x;
    }
    int64_t num = n * sumxy - sumx * sumy;
    int64_t den = n * sumx2 - sumx * sumx;
    return den ? (int32_t)(num / den) : 0;
}

int paper_precond_ok(const int32_t *prices, int n) {
    if (n < 3) return 0;
    return linreg_slope(prices, n) > 0;
}
