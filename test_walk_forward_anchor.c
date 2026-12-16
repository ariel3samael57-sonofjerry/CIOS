#include <stdint.h>

static uint32_t seed = 0xC105;

uint32_t rand_anchor(void) {
    seed = seed * 1103515245U + 12345U;
    return (seed >> 16) & 0x7FFF;
}

int test_walk_forward_anchor_randomization(void) {
    uint32_t a = rand_anchor();
    uint32_t b = rand_anchor();
    if (a == b) return 1;
    if ((a & 0xFF) > 240) return 1;
    return 0;
}
