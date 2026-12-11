#include <stdint.h>

/* paper-only fib retrace levels for analysis toolkit */
void fib_retrace(uint64_t high, uint64_t low, uint64_t *levels, int n) {
    static const uint64_t ratios[6] = {0, 236, 382, 500, 618, 786};
    uint64_t diff = high - low;
    if (n > 6) n = 6;
    for (int i = 0; i < n; i++) {
        levels[i] = low + (diff * ratios[i]) / 1000;
    }
}
