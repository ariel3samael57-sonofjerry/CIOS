#include <stdint.h>
static uint32_t pop_sizes[] = {64,128,256,512};
uint32_t evolve_pop_sweep(uint32_t idx) {
    if (idx >= 4) return 128;
    return pop_sizes[idx];
}
