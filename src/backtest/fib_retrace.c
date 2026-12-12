#include <stdint.h>

static int32_t fib_levels[5] = {236, 382, 500, 618, 786};

int32_t fib_retrace_scan(int32_t high, int32_t low, int32_t close) {
    if (high <= low) return 0;
    int32_t range = high - low;
    for (int i = 0; i < 5; i++) {
        int32_t lvl = low + (range * fib_levels[i]) / 1000;
        if (close >= lvl - 1 && close <= lvl + 1) return fib_levels[i];
    }
    return 0;
}
