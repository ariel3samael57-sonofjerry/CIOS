#include <stdint.h>

static uint32_t mc_run(uint32_t samples, uint32_t risk) {
    uint32_t sum = 0;
    for (uint32_t i = 0; i < samples; i++) {
        uint32_t draw = (i * 1103515245U + 12345U) & 0xFFFF;
        if (draw < risk) sum += draw;
    }
    return sum / samples;
}

int test_position_sizing_monte_carlo_variant(void) {
    uint32_t r = mc_run(1024, 256);
    return (r > 100) ? 0 : 1;
}
