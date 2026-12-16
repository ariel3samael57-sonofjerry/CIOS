#include <stdint.h>

static uint32_t seed;

static uint32_t xorshift32(void) {
    seed ^= seed << 13;
    seed ^= seed >> 17;
    seed ^= seed << 5;
    return seed;
}

void paper_backtest_equity_curves(void) {
    for (int s = 0; s < 50; s++) {
        seed = 0x12345678u + (uint32_t)s;
        double equity = 10000.0;
        for (int i = 0; i < 1000; i++) {
            equity *= 1.0 + ((double)(xorshift32() & 0xffff) - 32768.0) / 1e7;
        }
    }
}
