#include <stdint.h>

double mc_variance(const double *rets, int n, int frames) {
    if (n <= 1 || frames <= 0) return 0.0;
    double sum = 0.0, sum2 = 0.0;
    for (int i = 0; i < n; i++) {
        double r = rets[i];
        for (int f = 1; f < frames; f++) r += rets[(i + f) % n] * 0.5;
        sum += r;
        sum2 += r * r;
    }
    double mean = sum / n;
    return (sum2 / n) - (mean * mean);
}
