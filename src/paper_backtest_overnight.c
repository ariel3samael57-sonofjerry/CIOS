#include <stdint.h>

int backtest_overnight_hold(const int32_t *prices, int n, int hold_days) {
    if (!prices || n < 2 || hold_days < 1) return 0;
    int wins = 0;
    for (int i = 0; i + hold_days < n; i += hold_days) {
        if (prices[i + hold_days] > prices[i]) wins++;
    }
    return wins;
}
