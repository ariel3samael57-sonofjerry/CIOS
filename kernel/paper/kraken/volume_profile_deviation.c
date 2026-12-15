#include <stddef.h>

double volume_profile_deviation(const double *volumes, size_t n) {
    if (!volumes || n == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += volumes[i];
    double mean = sum / n;
    double var = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = volumes[i] - mean;
        var += d * d;
    }
    return var / n;
}
