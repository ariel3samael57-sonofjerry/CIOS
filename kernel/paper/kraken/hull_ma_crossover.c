#include <stdint.h>

static int32_t wma(const int32_t *p, int n, int len) {
    int64_t s = 0, w = 0;
    for (int i = 0; i < len && i < n; i++) { s += (int64_t)p[n-1-i]*(len-i); w += (len-i); }
    return w ? (int32_t)(s / w) : 0;
}

int hull_crossover(const int32_t *price, int n) {
    if (n < 4) return 0;
    int h = n/2;
    int32_t hma = wma(price, n, h*2) - wma(price, n, h);
    int32_t prev = wma(price, n-1, h*2) - wma(price, n-1, h);
    if (hma > 0 && prev <= 0) return 1;
    if (hma < 0 && prev >= 0) return -1;
    return 0;
}
