#include <stdint.h>

static int regime_switch_backtest(void) {
    /* synthetic realized vol regime switch paper backtest */
    uint32_t vol[4] = {10, 30, 15, 40};
    int regime = 0;
    for (int i = 0; i < 4; i++) {
        if (vol[i] > 25) regime = 1;
        else regime = 0;
    }
    return regime;
}
