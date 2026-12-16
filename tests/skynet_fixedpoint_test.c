#include <stdint.h>
#include <stdint.h>
#include <stdbool.h>

typedef int32_t fixed_t;
#define FIXED_SHIFT 16

static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }

bool test_fixed_add(void) {
    return fixed_add(0x10000, 0x10000) == 0x20000;
}

int main(void) {
    return test_fixed_add() ? 0 : 1;
}
#include "kernel/skynet/fixedpoint.h"

int main(void) {
    int32_t a = skynet_fixed_from_int(42);
    if (skynet_fixed_to_int(a) != 42) return 1;
    int32_t b = skynet_fixed_mul(a, skynet_fixed_from_int(2));
    if (skynet_fixed_to_int(b) != 84) return 1;
    return 0;
}
