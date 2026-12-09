#include <stdint.h>
#include "kernel/skynet/fixedpoint.h"

int main(void) {
    int32_t a = skynet_fixed_from_int(42);
    if (skynet_fixed_to_int(a) != 42) return 1;
    int32_t b = skynet_fixed_mul(a, skynet_fixed_from_int(2));
    if (skynet_fixed_to_int(b) != 84) return 1;
    return 0;
}
