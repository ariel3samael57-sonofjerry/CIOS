#include <stdint.h>

void gen_numeric_edges(int64_t *out, int n) {
    if (n < 6) return;
    out[0] = 0;
    out[1] = -0LL;
    out[2] = INT64_MAX;
    out[3] = INT64_MIN;
    out[4] = 1LL << 62;
    out[5] = -(1LL << 62);
}
