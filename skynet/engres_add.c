#include <stdint.h>

int64_t skynet_add_units(int64_t a, int64_t b, uint32_t unit_a, uint32_t unit_b) {
    if (unit_a != unit_b) return 0;
    return a + b;
}
