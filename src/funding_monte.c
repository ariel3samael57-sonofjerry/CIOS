#include <stdint.h>

/* paper-only Monte-Carlo funding-rate stress generator */
void funding_monte(uint64_t *scenarios, size_t n, uint64_t seed) {
    uint64_t s = seed ? seed : 0x123456789abcdefULL;
    for (size_t i = 0; i < n; i++) {
        s = s * 6364136223846793005ULL + 1;
        int64_t rate = (int64_t)(s >> 32) % 500 - 250; /* -2.5%..+2.5% */
        scenarios[i] = (uint64_t)rate;
    }
}
