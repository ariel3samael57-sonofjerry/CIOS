#include <stdint.h>

uint64_t skynet_rng_name(uint64_t seed) {
    return (seed * 6364136223846793005ULL) + 1;
}

void run_experiment(void) {
    (void)skynet_rng_name(0xC105);
}
