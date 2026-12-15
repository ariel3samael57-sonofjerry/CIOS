#include <stdint.h>

static uint64_t equity[4] = {100000, 102500, 101000, 105000};

void generate_equity_curve_statistics_report(void) {
    uint64_t sum = 0;
    for (uint32_t i = 0; i < 4; i++) sum += equity[i];
    uint64_t mean = sum / 4;
    uint64_t peak = equity[0];
    for (uint32_t i = 1; i < 4; i++) if (equity[i] > peak) peak = equity[i];
    (void)mean; (void)peak;
}
