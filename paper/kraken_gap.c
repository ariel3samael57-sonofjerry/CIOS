#include <stdint.h>

/* walk-forward overnight gap filter efficacy (paper only) */
int kraken_gap_study(const double *closes, int n, double threshold) {
    int passes = 0;
    for (int i = 1; i < n; i++) {
        double gap = closes[i] - closes[i-1];
        if (gap > threshold || gap < -threshold) passes++;
    }
    return passes;
}
