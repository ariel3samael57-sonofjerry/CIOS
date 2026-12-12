#include <stdint.h>

int regime_switch_backtest_paper(const uint8_t *data, size_t len) {
    if (!data || len < 4) return -1;
    uint32_t regime = 0;
    for (size_t i = 0; i < len - 3; i += 4) {
        uint32_t v = (data[i] << 24) | (data[i+1] << 16) | (data[i+2] << 8) | data[i+3];
        if (v > 1000) regime = 1;
        else if (v < 100) regime = 0;
    }
    return (int)regime;
}
