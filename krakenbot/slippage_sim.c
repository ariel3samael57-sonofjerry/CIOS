#include <stdint.h>

/* paper-only Monte-Carlo slippage simulator for krakenbot backtests */
uint32_t mc_slip(uint32_t mid, uint32_t vol, uint32_t seed) {
    uint32_t r = (seed * 1103515245u + 12345u) & 0xffffu;
    uint32_t slip = (r * vol) >> 16;
    return mid + (slip & 0x7fu);
}
