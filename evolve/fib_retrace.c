#include <stdint.h>

/* paper-only fib retrace simulator */
void fib_levels(uint64_t hi, uint64_t lo, uint64_t *out, int n) {
    if (n < 7 || hi <= lo) return;
    uint64_t d = hi - lo;
    out[0] = hi;
    out[1] = hi - (d * 236) / 1000;
    out[2] = hi - (d * 382) / 1000;
    out[3] = hi - (d * 500) / 1000;
    out[4] = hi - (d * 618) / 1000;
    out[5] = hi - (d * 786) / 1000;
    out[6] = lo;
}
