#include <stddef.h>

int volume_profile_filter(const double *volumes, size_t n, double threshold) {
    if (!volumes || n == 0) return 0;
    double total = 0.0;
    for (size_t i = 0; i < n; i++) total += volumes[i];
    double avg = total / n;
    double high_vol = 0.0;
    for (size_t i = 0; i < n; i++) if (volumes[i] > high_vol) high_vol = volumes[i];
    return (high_vol / avg) >= threshold ? 1 : 0;
}
