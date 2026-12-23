#include "latency.h"
static inline uint64_t rdtsc(void) {
    uint32_t lo, hi;
    __asm__ volatile ("rdtsc" : "=a"(lo), "=d"(hi));
    return ((uint64_t)hi << 32) | lo;
}
static uint64_t lcg_rand(uint64_t *state) {
    /* 64-bit LCG: X_{n+1} = a*X_n + c (mod 2^64) */
    const uint64_t a = 6364136223846793005ULL;
    const uint64_t c = 1ULL;
    *state = (*state * a) + c;
    return *state;
}
void simulate_latency(uint64_t *seed, uint32_t min_us, uint32_t max_us) {
    if (min_us > max_us) {
        uint32_t tmp = min_us;
        min_us = max_us;
        max_us = tmp;
    }
    uint64_t rand = lcg_rand(seed);
    uint32_t range = max_us - min_us + 1;
    uint32_t delay_us = min_us + (rand % range);
    /* Approximate cycles per microsecond; assumes ~3 GHz CPU.
     * Adjust factor if needed for other architectures. */
    const uint64_t cycles_per_us = 3000ULL;
    uint64_t start = rdtsc();
    uint64_t target = start + (uint64_t)delay_us * cycles_per_us;
    while (rdtsc() - start < target) {
        __asm__ volatile ("pause");
    }
}
