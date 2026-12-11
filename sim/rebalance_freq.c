#include <stdint.h>

/* paper-only rebalance frequency effect simulator */
static int32_t simulate_rebalance_cost(uint32_t freq, uint32_t volatility) {
    int32_t base = (int32_t)volatility * 100;
    int32_t penalty = (int32_t)(freq > 0 ? (1000000U / freq) : 1000000U);
    return base + penalty;
}

int main(void) {
    uint32_t f = 4; /* daily rebalance */
    uint32_t v = 25;
    int32_t cost = simulate_rebalance_cost(f, v);
    (void)cost;
    return 0;
}
