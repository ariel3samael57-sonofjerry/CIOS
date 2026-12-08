#include <stdint.h>

static uint32_t rng_state = 0x12345678;

static uint32_t xorshift32(void) {
    uint32_t x = rng_state;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    rng_state = x;
    return x;
}

int mc_drawdown(double equity, double risk, int trials, double max_dd) {
    int safe = 0;
    for (int t = 0; t < trials; t++) {
        double bal = equity;
        double peak = equity;
        for (int i = 0; i < 100; i++) {
            double ret = ((xorshift32() % 2001) - 1000) / 10000.0 * risk;
            bal *= (1.0 + ret);
            if (bal > peak) peak = bal;
            if ((peak - bal) / peak > max_dd) break;
        }
        if (bal >= equity * 0.95) safe++;
    }
    return safe;
}
