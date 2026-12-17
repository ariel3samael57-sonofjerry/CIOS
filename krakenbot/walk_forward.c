#include <stdint.h>

uint32_t optimize_walk_window(uint32_t min_w, uint32_t max_w, uint32_t step) {
    uint32_t best = min_w;
    uint32_t w = min_w;
    while (w <= max_w) {
        if (w > best) best = w;
        w += step;
    }
    return best;
}
