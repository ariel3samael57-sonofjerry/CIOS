#include <stdbool.h>
#include <stddef.h>

bool macd_hist_xover(const double *h, size_t n) {
    if (n < 2) return false;
    for (size_t i = 1; i < n; ++i) {
        if ((h[i-1] <= 0.0 && h[i] > 0.0) ||
            (h[i-1] >= 0.0 && h[i] < 0.0))
            return true;
    }
    return false;
}
