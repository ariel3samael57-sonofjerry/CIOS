#include <stdint.h>

static const double fib_ext[4] = {1.618, 2.0, 2.618, 4.236};

double fib_extension(uint32_t level) {
    if (level >= 4) return 0.0;
    return fib_ext[level];
}
