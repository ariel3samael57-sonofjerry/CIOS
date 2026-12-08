#include <stdint.h>

uint64_t synth_slippage(uint64_t mid, uint64_t qty, uint64_t depth) {
    if (depth == 0) return mid;
    uint64_t impact = (qty * 10000) / depth;
    if (impact > 500) impact = 500;
    return mid + impact;
}
