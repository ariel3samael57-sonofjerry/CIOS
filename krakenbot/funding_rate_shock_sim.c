#include <stdint.h>

/* paper-only funding-rate shock simulator for krakenbot reports */
int32_t funding_rate_shock_sim(uint32_t steps, double base_rate) {
    double shock = 0.0;
    for (uint32_t i = 0; i < steps; i++) {
        shock += (base_rate * 0.01) * ((i % 3) - 1);
    }
    return (int32_t)(shock * 10000);
}
