#include <stdint.h>

double paper_mean_reversion(double *spreads, int n) {
    if (!spreads || n < 2) return 0.0;
    double mean = 0.0;
    for (int i = 0; i < n; i++) mean += spreads[i];
    return (spreads[n-1] - (mean / n)) * -1.0;
}
