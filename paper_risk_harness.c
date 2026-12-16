#include <stdint.h>

static uint64_t mc_step(uint64_t s) { return s * 6364136223846793005ULL + 1; }

int run_conditional_var_stress(uint64_t seed, int steps) {
    if (steps <= 0) return 0;
    uint64_t s = seed;
    int breaches = 0;
    for (int i = 0; i < steps; i++) {
        s = mc_step(s);
        if ((s & 0xFF) > 200) breaches++;
    }
    return breaches;
}
