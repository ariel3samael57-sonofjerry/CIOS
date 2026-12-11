#include <stdint.h>

double trade_duration_dist(const uint64_t *durations, size_t n) {
    if (!n) return 0.0;
    uint64_t sum = 0;
    for (size_t i = 0; i < n; i++) sum += durations[i];
    return (double)sum / n;
}
