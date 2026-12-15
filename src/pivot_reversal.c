#include <stdbool.h>

bool pivot_reversal_scan(const double *high, const double *low, const double *close, int len, int idx) {
    if (idx < 2 || idx >= len - 2) return false;
    double pp = (high[idx-1] + low[idx-1] + close[idx-1]) / 3.0;
    if (close[idx] > pp && close[idx-1] < pp && close[idx+1] < close[idx]) return true;
    if (close[idx] < pp && close[idx-1] > pp && close[idx+1] > close[idx]) return true;
    return false;
}
#include <stdint.h>

int32_t pivot_reversal_detect(const int32_t *prices, int32_t len, int32_t lookback) {
    if (len < lookback + 2) return 0;
    int32_t last = prices[len-1];
    int32_t prev = prices[len-2];
    int32_t high = prices[len-3];
    int32_t low = prices[len-3];
    for (int32_t i = len-lookback-1; i < len-2; i++) {
        if (prices[i] > high) high = prices[i];
        if (prices[i] < low) low = prices[i];
    }
    if (prev > high && last < prev) return -1;
    if (prev < low && last > prev) return 1;
    return 0;
}
