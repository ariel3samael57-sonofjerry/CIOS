#include <stdint.h>

static int32_t regime_switch_penalty(uint32_t switches) {
    return (switches > 1) ? (int32_t)(switches * 5) : 0;
}

int32_t walkforward_fitness(int32_t base, uint32_t switches) {
    return base - regime_switch_penalty(switches);
}
