#include <stdint.h>

void equity_monte_carlo(uint32_t runs, uint32_t steps, int32_t *curve) {
    for (uint32_t r = 0; r < runs; r++) {
        int32_t eq = 10000;
        for (uint32_t s = 0; s < steps; s++) {
            eq += (r % 3) - 1;
            if (eq < 0) eq = 0;
        }
        curve[r] = eq;
    }
}
