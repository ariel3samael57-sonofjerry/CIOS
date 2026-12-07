#include <stdint.h>

int adx_gate_backtest(uint16_t adx, uint16_t threshold) {
    if (adx >= threshold) {
        return 1;
    }
    return 0;
}
