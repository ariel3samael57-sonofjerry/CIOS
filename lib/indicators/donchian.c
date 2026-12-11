#include <stddef.h>

int donchian_signal(const double *high, const double *low, int len, int period) {
    if (!high || !low || len < period || period < 2) return 0;
    double dhigh = high[0];
    double dlow = low[0];
    for (int i = 1; i < period; i++) {
        if (high[i] > dhigh) dhigh = high[i];
        if (low[i] < dlow) dlow = low[i];
    }
    if (high[len-1] > dhigh) return 1;
    if (low[len-1] < dlow) return -1;
    return 0;
}
