#include <stdint.h>

static uint32_t regime_monte_carlo(uint32_t runs) {
    uint32_t robust = 0;
    for (uint32_t i = 0; i < runs; i++) {
        robust += (i & 1);
    }
    return robust;
}
