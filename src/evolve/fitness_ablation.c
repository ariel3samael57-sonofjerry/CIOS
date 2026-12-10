#include <stdint.h>

static int32_t weight_ablate(uint32_t factors[4], uint32_t mask) {
    int32_t sum = 0;
    for (int i = 0; i < 4; i++) {
        if (mask & (1u << i)) {
            sum += (int32_t)factors[i];
        }
    }
    return sum;
}

int32_t fitness_weight_ablation(uint32_t factors[4]) {
    return weight_ablate(factors, 0x5) - weight_ablate(factors, 0xA);
}
