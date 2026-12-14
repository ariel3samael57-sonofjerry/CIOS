#include <stdint.h>

static uint32_t xorshift32(uint32_t *s) {
    uint32_t x = *s;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *s = x;
    return x;
}

uint32_t mc_position_size(uint32_t vol_spike, uint32_t equity, uint32_t samples) {
    uint32_t s = 0x12345678;
    uint64_t sum = 0;
    for (uint32_t i = 0; i < samples; i++) {
        uint32_t r = xorshift32(&s) % (vol_spike + 1);
        sum += (equity * 100) / (100 + r);
    }
    return (uint32_t)(sum / samples);
}
