#include <stdint.h>

/* paper-only slippage sim from depth */
uint64_t cios_slippage(uint64_t depth, uint64_t size) {
    if (depth == 0) return size;
    if (size <= depth) return 0;
    return (size - depth) * 2; /* linear model */
}
