#include <stdint.h>

static const double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

int paper_fib_signal(uint64_t high, uint64_t low, uint64_t close) {
    if (high <= low) return 0;
    uint64_t range = high - low;
    uint64_t retrace = high - close;
    for (int i = 0; i < 7; i++) {
        uint64_t level = low + (uint64_t)(range * fib_levels[i]);
        if (retrace <= level + (range / 100) && retrace >= level - (range / 100)) return i + 1;
    }
    return 0;
}
