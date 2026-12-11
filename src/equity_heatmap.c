#include <stdint.h>
void equity_heatmap(uint32_t* buf, size_t w, size_t h, double* params) {
    for (size_t y=0; y<h; y++) for (size_t x=0; x<w; x++) {
        buf[y*w+x] = (uint32_t)((params[0]*x + params[1]*y) * 100.0);
    }
}
