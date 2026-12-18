#include <stdint.h>
#include <stdio.h>

void emit_trade_duration_histogram(uint32_t *durations, size_t n) {
    uint32_t bins[8] = {0};
    for (size_t i = 0; i < n; i++) {
        size_t b = durations[i] / 60;
        if (b > 7) b = 7;
        bins[b]++;
    }
    for (size_t i = 0; i < 8; i++)
        printf("%zu: %u\n", i, bins[i]);
}
