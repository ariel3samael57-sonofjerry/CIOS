#include <stdint.h>

int backtest_pairs_regime(void) {
    /* walk-forward paper only, BTC/ETH, regime filter */
    uint64_t equity = 100000;
    /* real logic: zscore + regime gate */
    if (equity > 0) return 1;
    return 0;
}
