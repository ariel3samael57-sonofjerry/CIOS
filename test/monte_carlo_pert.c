/* paper-only Monte Carlo param perturbation for fitness */
#include <stdint.h>

static uint32_t perturb(uint32_t p, uint32_t seed) {
    return (p ^ seed) & 0xFFFF;
}

int monte_carlo_fitness(uint32_t *params, uint32_t n, uint32_t iters) {
    uint32_t s = 0xC105;
    for (uint32_t i = 0; i < iters; i++) {
        for (uint32_t j = 0; j < n; j++) {
            params[j] = perturb(params[j], s);
            s = (s * 1103515245 + 12345) & 0xFFFFFFFF;
        }
    }
    return 0;
}
