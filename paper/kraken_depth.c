#include <stdint.h>

/* paper kraken depth simulator: models bid/ask to compute realistic fill */
uint64_t cios_paper_depth_fill(uint64_t order_size, uint64_t bid_depth, uint64_t ask_depth) {
    uint64_t total_depth = bid_depth + ask_depth;
    if (total_depth == 0) return 0;
    uint64_t fill = (order_size * 100) / total_depth;
    if (fill > order_size) fill = order_size;
    return fill;
}
