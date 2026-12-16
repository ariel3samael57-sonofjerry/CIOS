#include <stdint.h>

static int32_t pair_zscore(int32_t spread, int32_t mean, int32_t std) {
    if (std == 0) return 0;
    return ((spread - mean) * 1000) / std;
}

int backtest_mean_reversion(void) {
    int32_t prices[4] = {100, 102, 98, 101};
    int32_t mean = 100;
    int32_t std = 2;
    int32_t s = prices[0] - prices[1];
    int32_t z = pair_zscore(s, mean, std);
    if (z > 2000) return 1;
    if (z < -2000) return -1;
    return 0;
}
