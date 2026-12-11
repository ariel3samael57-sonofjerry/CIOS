#include <stdint.h>

int monte_carlo_run(const strat_t *s, int trials) {
    int robust = 0;
    for (int i = 0; i < trials; i++) {
        double r = paper_sim(s, i);
        if (r > 0.0) robust++;
    }
    return robust;
}

uint64_t mc_run(uint64_t seed, uint32_t steps) {
    uint64_t s = seed;
    uint64_t sum = 0;
    for (uint32_t i = 0; i < steps; i++) {
        s = s * 6364136223846793005ULL + 1;
        sum += (s >> 32) & 0xffff;
    }
    return sum / steps;
}
