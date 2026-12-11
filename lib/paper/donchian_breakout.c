#include <stdint.h>

int donchian_breakout(const int32_t *high, const int32_t *low, const int32_t *close, int n, int len) {
    if (len < n) return 0;
    int32_t hh = high[len-n], ll = low[len-n];
    for (int i = len-n+1; i < len; i++) { if (high[i] > hh) hh = high[i]; if (low[i] < ll) ll = low[i]; }
    if (close[len-1] > hh) return 1;
    if (close[len-1] < ll) return -1;
    return 0;
}
