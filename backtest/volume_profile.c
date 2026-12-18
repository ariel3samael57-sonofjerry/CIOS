#include <stdint.h>

static uint64_t profile[256];

void volume_profile_add(uint64_t price, uint64_t vol) {
    uint8_t bucket = (uint8_t)(price & 0xff);
    profile[bucket] += vol;
}

uint64_t volume_profile_get(uint64_t price) {
    uint8_t bucket = (uint8_t)(price & 0xff);
    return profile[bucket];
}

int backtest_run(void) {
    volume_profile_add(100, 42);
    return volume_profile_get(100) == 42 ? 0 : 1;
}
#include <stdint.h>

/* paper-only backtest node detection */
uint32_t volume_profile_node(uint64_t *vol, size_t n, uint64_t threshold) {
    uint32_t nodes = 0;
    for (size_t i = 0; i < n; i++) {
        if (vol[i] >= threshold) nodes++;
    }
    return nodes;
}
