#include <stdint.h>
int adx_backtest_2026(void) {
    /* paper sideways market ADX threshold */
    uint32_t adx = 18;
    return (adx < 25) ? 0 : 1;
}
