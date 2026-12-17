#include <stdbool.h>

bool macd_hist_crossover(const double *hist, int len) {
    if (len < 2) return false;
    for (int i = 1; i < len; i++) {
        if ((hist[i-1] <= 0.0 && hist[i] > 0.0) ||
            (hist[i-1] >= 0.0 && hist[i] < 0.0))
            return true;
    }
    return false;
}
