#include <stdint.h>

static int32_t linreg_slope(const int32_t *x, int n) {
    int64_t sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (int i = 0; i < n; i++) {
        sumx += i;
        sumy += x[i];
        sumxy += (int64_t)i * x[i];
        sumx2 += (int64_t)i * i;
    }
    int64_t num = n * sumxy - sumx * sumy;
    int64_t den = n * sumx2 - sumx * sumx;
    return den ? (int32_t)(num / den) : 0;
}

int32_t lr_channel_breakout(const int32_t *prices, int len, int32_t *upper, int32_t *lower) {
    if (len < 3) return 0;
    int32_t slope = linreg_slope(prices, len);
    int32_t mid = prices[len-1];
    int32_t dev = 0;
    for (int i = 0; i < len; i++) dev += (prices[i] > mid) ? (prices[i]-mid) : (mid-prices[i]);
    *upper = mid + (dev / len) + slope;
    *lower = mid - (dev / len) + slope;
    return (prices[len-1] > *upper) ? 1 : (prices[len-1] < *lower) ? -1 : 0;
}
