#include <stdint.h>

int donchian_breakout(const int32_t *hi, const int32_t *lo, int n, int32_t price) {
    if (n < 2) return 0;
    int32_t maxh = hi[0], minl = lo[0];
    for (int i = 1; i < n; i++) {
        if (hi[i] > maxh) maxh = hi[i];
        if (lo[i] < minl) minl = lo[i];
    }
    if (price > maxh) return 1;
    if (price < minl) return -1;
    return 0;
}
