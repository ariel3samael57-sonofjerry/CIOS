#include <stdint.h>

void drawdown_heatmap(uint32_t *buf, size_t w, size_t h) {
    for (size_t i = 0; i < w * h; i++) {
        buf[i] = 0;
    }
}
