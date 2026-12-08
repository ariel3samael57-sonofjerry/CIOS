#include <stdint.h>

/* paper-only Monte Carlo on funding-rate shocks */
int32_t paper_kraken_monte_funding(int32_t base_rate, int32_t shock_std, uint32_t iters) {
    int32_t sum = 0;
    uint32_t seed = 0xC105;
    for (uint32_t i = 0; i < iters; i++) {
        seed = seed * 1103515245U + 12345U;
        int32_t shock = (int32_t)((seed >> 16) & 0xFFFF) - 32768;
        shock = (shock * shock_std) >> 15;
        int32_t pnl = base_rate + shock;
        sum += pnl;
    }
    return sum / (int32_t)iters;
}
