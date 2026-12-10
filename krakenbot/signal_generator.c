#include <stdint.h>

uint64_t fib_target(uint32_t n) {
    if (n == 0) return 0;
    if (n == 1) return 1;
    uint64_t a = 0, b = 1;
    for (uint32_t i = 2; i <= n; i++) {
        uint64_t t = a + b;
        a = b;
        b = t;
    }
    return b;
}
