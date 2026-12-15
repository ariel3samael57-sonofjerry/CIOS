#include <stdint.h>

static uint64_t xorshift64(uint64_t *s) {
    uint64_t x = *s;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    *s = x;
    return x;
}

double kraken_inject_noise(double price, uint64_t *seed) {
    uint64_t r = xorshift64(seed);
    double n = ((double)(r & 0xffff) / 32768.0) - 1.0;
    return price * (1.0 + n * 0.001);
}
