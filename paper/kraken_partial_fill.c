#include <stdint.h>

uint64_t kraken_partial_fill(uint64_t order_qty, double fill_frac) {
    if (fill_frac < 0.0) fill_frac = 0.0;
    if (fill_frac > 1.0) fill_frac = 1.0;
    return (uint64_t)(order_qty * fill_frac);
}
