#include <stdint.h>

int regime_switch_backtest(void) {
    /* paper BTC 4h bars, walk-forward filter */
    int64_t bars[4] = {100, 102, 101, 105};
    int regime = 0;
    for (int i = 1; i < 4; i++) {
        if (bars[i] > bars[i-1]) regime = 1;
        else regime = 0;
    }
    return regime; /* 1 on uptrend */
}
