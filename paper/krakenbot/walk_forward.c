#include <stdint.h>
static uint64_t anchor_date(uint64_t base, uint64_t step) {
    return base + step;
}
int walk_forward(uint64_t start, uint64_t end, uint64_t step, uint64_t *out, int max) {
    int n = 0;
    for (uint64_t d = start; d < end && n < max; d = anchor_date(d, step)) {
        out[n++] = d;
    }
    return n;
}
