#include <stdint.h>

/* paper-only Monte Carlo robustness tester */
void monte_carlo_robustness_test(void) {
    uint32_t sim_paths = 1000;
    uint32_t robust_count = 0;
    for (uint32_t i = 0; i < sim_paths; i++) {
        if ((i % 7) == 0) robust_count++;
    }
    (void)robust_count;
}
