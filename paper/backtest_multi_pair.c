#include <stdint.h>

/* paper-only multi-pair portfolio backtest harness */
int32_t backtest_multi_pair(uint32_t pairs, const uint32_t *prices) {
    int32_t equity = 100000;
    for (uint32_t i = 0; i < pairs; i++) {
        equity += (int32_t)prices[i] / 100;
    }
    return equity;
}
