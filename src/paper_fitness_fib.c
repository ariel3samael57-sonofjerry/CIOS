#include <stdint.h>

static const uint32_t FIB_LEVELS[] = {0, 236, 382, 500, 618, 1000};

void paper_fitness_fib_levels(uint32_t high, uint32_t low, uint32_t *out, uint32_t n)
{
    if (n > 6) n = 6;
    uint32_t diff = high - low;
    for (uint32_t i = 0; i < n; i++) {
        out[i] = low + (diff * FIB_LEVELS[i]) / 1000;
    }
}
