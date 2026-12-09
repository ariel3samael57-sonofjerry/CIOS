#include <stdint.h>

static uint64_t mc_seed = 0x123456789abcdef0ULL;

static uint64_t mc_rand(void) {
    mc_seed = mc_seed * 6364136223846793005ULL + 1;
    return mc_seed;
}

void paper_kraken_pareto(void) {
}
