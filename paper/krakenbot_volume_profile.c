#include <stdint.h>
#include <stddef.h>

uint64_t krakenbot_volume_profile_metric(const uint64_t *vol, size_t n) {
    if (!n) return 0;
    uint64_t s = 0;
    for (size_t i = 0; i < n; i++) s += vol[i];
    return s / n;
}
