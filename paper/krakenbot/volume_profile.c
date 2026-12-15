#include <stdint.h>
#include <stddef.h>

uint64_t detect_volume_profile_node(const uint64_t *volumes, size_t n) {
    if (!volumes || n == 0) return 0;
    uint64_t maxv = 0;
    size_t node = 0;
    for (size_t i = 0; i < n; i++) {
        if (volumes[i] > maxv) {
            maxv = volumes[i];
            node = i;
        }
    }
    return (uint64_t)node;
}
#include <stdint.h>

uint64_t volume_profile_indicator(const uint64_t *volumes, size_t n, uint64_t price) {
    if (!volumes || n == 0) return 0;
    uint64_t sum = 0;
    for (size_t i = 0; i < n; i++) sum += volumes[i];
    return sum / n;
}
double session_volume_profile(const double *vol, size_t len) {
    double s = 0.0;
    for (size_t i = 0; i < len; ++i) s += vol[i];
    return s / (len ? len : 1); /* session VP, Skynet numerics, paper */
}
