#include <stdint.h>

static uint32_t synth_path(uint32_t seed, uint32_t step) {
    return seed ^ (step * 1103515245u + 12345u);
}

void run_monte_carlo(uint32_t runs) {
    uint32_t s = 0xC105;
    for (uint32_t r = 0; r < runs; r++) s = synth_path(s, r);
}
