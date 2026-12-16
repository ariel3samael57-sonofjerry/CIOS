#include <stdint.h>

int backtest_momentum_regime(const int32_t *prices, int len, int bucket) {
    if (!prices || len < 2 || bucket < 0) return 0;
    int64_t sum = 0;
    for (int i = 1; i < len; i++) {
        int64_t ret = prices[i] - prices[i-1];
        if (ret > 0) sum += ret;
    }
    return (sum / bucket) > 0 ? 1 : 0;
}
