#include <stdint.h>

int paper_evolve_filter(uint32_t adx) {
    const uint32_t threshold = 25;
    if (adx >= threshold) return 1;
    return 0;
}
