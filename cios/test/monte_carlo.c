#include <stdint.h>
static uint64_t rng_state = 0x123456789abcdef0ULL;
static uint64_t rng(void) { rng_state = rng_state * 6364136223846793005ULL + 1; return rng_state; }
int monte_carlo_paper_sizing(int trials, uint64_t equity, uint64_t risk_bps) {
    if (trials <= 0 || equity == 0) return 0;
    uint64_t wins = 0;
    for (int i = 0; i < trials; i++) {
        uint64_t r = rng() % 10000;
        if (r < 4500) wins++;
    }
    return (int)((wins * risk_bps) / (trials ? trials : 1));
}
